/* Ohio Swarm Line: one-car-at-a-time traffic model. Traffic engineer, wave 2, December 25, 2026.
 * Build: bash work/lead/cc.sh traffic.c traffic.js     Run: node traffic.js key=value ...   (prints one JSON line; run.py drives it)
 *
 * Grown from bug/swarm_fixed.c (catch-up measured from the string's first car). New here:
 *   - the settled I-71 line: 227 miles, port to port, with the two city ends as slow "end links"
 *   - a rush hour, real empty cars, a limited fleet, port stands, junction queues, a blocked track, timed groups
 * How a junction works: every loose group needs its own slot of GAP seconds plus its length at 45 mph. One queue where a track comes
 * in (cars that go different ways there are separate groups) and one where a track goes out. Cars going the same way stay locked.
 * Left out: breakdowns, weather, meets on the single-track state line, running round a blockage on the other track. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
enum { HUBS = 20, LEGS = 21, CAP = 10, E = 2 * LEGS };
static const double CRUISE = 45, CHASE = 50, CARFT = 43.67;
static const char *HUB[HUBS] = {"Cleveland","Elyria-Lorain","Mansfield","Columbus North","Columbus South","Jeffersonville","Cincinnati","Middletown","Dayton","Springfield",
  "Sidney-Anna","Lima","Findlay","Toledo","Sandusky-Norwalk","Lordstown","Newark","Coshocton","Dennison","Mingo Junction"};
static const double PULL[HUBS] = {2.1,.31,.14,1.1,1.1,.15,2.1,.20,.81,.14,.18,.12,.10,.62,.14,.45,.18,.05,.09,.25}; /* metro population, millions: sim/swarm.c */
static const double LON[HUBS] = {-81.8,-82.1,-82.4,-82.88,-82.93,-83.56,-84.4,-84.35,-84.19,-83.8,-84.18,-84.07,-83.68,-83.56,-82.62,-80.87,-82.4,-81.86,-81.33,-80.63};
static const double LAT[HUBS] = {41.38,41.38,40.7,40.12,39.85,39.63,39.23,39.5,39.87,39.9,40.37,40.74,41.04,41.57,41.33,41.17,40.06,40.27,40.395,40.32};
/* mi = miles on our line. link = I-71 miles past the end of the line; la = 1 when the link is at town a, 2 at town b */
static struct { int a, b; double mi, link; int at; } LEG[LEGS] = {
  {0,1,24},{1,14,32},{14,13,55},{0,2,58.4,4.4,1},{2,3,54.0},{3,4,34.8},{4,5,39.3},{5,6,40.5,11.9,2},
  {6,7,33},{7,8,24},{8,10,38},{10,11,34},{11,12,33},{12,13,45},{4,9,44},{9,8,26},{0,15,55},{4,16,33},{16,17,36},{17,18,33},{18,19,45}};
/* share of the day's boxes ready in each hour, times 24. Adds to 24, busiest 2.5 like the port engineer's. Guess */
static const double DAYSHAPE[24] = {.2,.2,.2,.2,.2,.6,1.4,2.2,2.5,2.1,1.7,1.5,1.4,1.5,1.6,1.6,1.4,1.0,.7,.5,.4,.3,.3,.3};

/* settings, all from the command line */
static double boxes = 6000, days = 10, fleet = 2000, slot = 0, imb = .2, rush = 1, dexp = .7, GAP = 15, LINKMPH = 20, LINKX = 1.25, LINKWAIT = 10, blockh = 0, blockat = 8, flowx = 1, joinmi = 1, splitmi = 1.8, trainlen = CAP, chaseto = .6, DW = 2.0;
static int seed = 1, named = 0, blockleg = 5, blockdir = 0, keepthru = 1, i71only = 0, oldlegs = 0; static char *trips = 0;

static unsigned long long rs[2];
static double rnd(void) { unsigned long long x = rs[0], y = rs[1]; rs[0] = y; x ^= x << 23; rs[1] = x ^ y ^ (x >> 17) ^ (y >> 26); return ((rs[1] + y) >> 11) * (1.0 / 9007199254740992.0); }

typedef struct { double t; int kind, a; } Event;            /* times in hours */
enum { READY, ARRIVE, FREE, SLOT, PLAN, ENTER };
static Event *hp; static int hn, hcap;
static void push(double t, int kind, int a) {
  if (hn == hcap) hp = realloc(hp, (hcap = hcap ? 2 * hcap : 4096) * sizeof *hp);
  int i = hn++; while (i && hp[(i - 1) / 2].t > t) { hp[i] = hp[(i - 1) / 2]; i = (i - 1) / 2; } hp[i] = (Event){t, kind, a};
}
static Event pop(void) { Event top = hp[0], last = hp[--hn]; int i = 0; for (;;) { int c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && hp[c + 1].t < hp[c].t) c++; if (hp[c].t >= last.t) break; hp[i] = hp[c]; i = c; } hp[i] = last; return top; }

typedef struct { int from, to, full; double ready, plan, gotcar; } Trip;   /* a loaded box, or an empty move */
static Trip *T; static int nT, capT;
static int newtrip(int f, int t, int full, double ready) { if (nT == capT) T = realloc(T, (capT = capT ? 2 * capT : 8192) * sizeof *T); T[nT] = (Trip){f, t, full, ready, 0, 0}; return nT++; }
typedef struct { int n, id[CAP], groups, gn[CAP], e; double gc[CAP], lead, arrive; double held; } Str; /* a string on a leg */
static Str *S; static int nS, capS;
static Str *block; static int nB, capB;          /* blocks waiting to enter a leg (Str reused) */

static double dist[HUBS][HUBS], w[HUBS][HUBS]; static int nxt[HUBS][HUBS], dl[HUBS][HUBS];
static double out_free[E], in_free[E], out_q[E], in_q[E], out_busy[E], in_busy[E], worst_out[E], worst_in[E]; static long flow[E], qn[E], qi[E], blocks_in[E];
static int last[E]; static int wait_n[E], *wait_id[E], wait_cap[E];
static int idle[HUBS], coming[HUBS], inbound[HUBS], qh[HUBS], *Q[HUBS], qhead[HUBS], qcap[HUBS];
static double outrate[HUBS], inrate[HUBS]; static double t0, t1;    /* only trips ready between t0 and t1 are counted */
static double m_all, m_lock, m_str, m_drag, m_full, m_71, m_empty, m_link; static double blk0 = -1, blk1 = -1, blk_free; static int blk_e = -1; static int heldcars, heldstr;
/* break-railroad: many breakdowns, and a log of every string through every junction */
#define BMAX 400
static double bt[E][BMAX], bl[E][BMAX], bx[E][BMAX], bfree[E][BMAX]; static int bn_[E]; static FILE *jf; static long rrheld; static double rrheldh;
static double *hoursum; static FILE *tf;

static double drag_share(double k) { return k <= 1 ? 1 : k == 2 ? .65 : (1.3 + (k - 2) * .3) / k; }
static int counted(int id) { return T[id].ready >= t0 && T[id].ready < t1; }
static double linkh(int e) { return LEG[e / 2].link > 0 ? LEG[e / 2].link * LINKX / LINKMPH + LINKWAIT / 60 : 0; }
static double plan_h(int a, int b) { double h = 0; while (a != b) { int e = dl[a][nxt[a][b]]; h += LEG[e / 2].mi / CRUISE + linkh(e); a = nxt[a][b]; } return h; }
static double shape(double t) { double h = fmod(t, 24); return fmax(0, 1 + (DAYSHAPE[(int)h] - 1) * rush); }

static void add_group(Str *s, int si, Str *b, double c) { s->gn[s->groups] = b->n; s->gc[s->groups++] = c; for (int i = 0; i < b->n; i++) s->id[s->n++] = b->id[i]; (void)si; }
static void enter(int e, Str b, double t) {              /* group b rolls onto leg e at time t */
  double L = LEG[e / 2].mi; Str *s = last[e] >= 0 ? &S[last[e]] : 0;
  double extra = linkh(e); int d = e & 1, linkfirst = (LEG[e / 2].at == 1 && !d) || (LEG[e / 2].at == 2 && d);
  double on = linkfirst ? t + extra : t;                 /* when it reaches our own line */
  flow[e] += b.n;
  if (s && s->n + b.n <= trainlen && s->arrive > on) {
    double c = (on - s->lead) * CRUISE * CHASE / (CHASE - CRUISE) + joinmi; if (on - s->lead < 1e-9) c = 0;
    double p = L / 2; if (s->held > 0 && c > p && on + p / CHASE < s->lead + p / CRUISE + s->held) c = p;
    if (c < chaseto * L) { add_group(s, last[e], &b, c); return; }  /* past 60% of the leg the chase burns more than the lock saves */
  }
  if (nS == capS) S = realloc(S, (capS = capS ? 2 * capS : 4096) * sizeof *S);
  s = &S[nS]; memset(s, 0, sizeof *s); s->e = e; s->lead = on; add_group(s, nS, &b, 0);
  if (e == blk_e) { double pass = on + L / 2 / CRUISE; if (pass >= blk0 && pass < fmax(blk1, blk_free)) { double go = fmax(blk1, blk_free); s->held = go - pass; blk_free = go + (GAP + trainlen * CARFT / 66) / 3600; heldstr++; } }
  for (int k = 0; k < bn_[e]; k++) { double pass = on + s->held + bx[e][k] / CRUISE, end = fmax(bt[e][k] + bl[e][k], bfree[e][k]); if (pass >= bt[e][k] && pass < end) { s->held += end - pass; bfree[e][k] = end + (GAP + b.n * CARFT / 66) / 3600; rrheld += b.n; rrheldh += (end - pass) * b.n; } }
  s->arrive = on + L / CRUISE + s->held + (linkfirst ? 0 : extra);
  push(s->arrive, ARRIVE, nS); last[e] = nS++;
}
static void to_leg(int e, Str *b, double t) {            /* queue for the way out onto leg e */
  double st = fmax(t, out_free[e]), svc = (GAP + b->n * CARFT / 66) / 3600; out_free[e] = st + svc;
  if (t >= t0 && t < t1) { out_q[e] += st - t; qn[e]++; out_busy[e] += svc; if (st - t > worst_out[e]) worst_out[e] = st - t; }
  if (nB == capB) block = realloc(block, (capB = capB ? 2 * capB : 4096) * sizeof *block);
  block[nB] = *b; block[nB].e = e; push(st, ENTER, nB++);
}
static void leave(int id, double t) {                    /* a car is loaded (or empty) and starts out */
  int e = dl[T[id].from][nxt[T[id].from][T[id].to]];
  if (slot > 0) { if (wait_n[e] == wait_cap[e]) wait_id[e] = realloc(wait_id[e], (wait_cap[e] = wait_cap[e] ? 2 * wait_cap[e] : 64) * sizeof(int)); wait_id[e][wait_n[e]++] = id; }
  else { Str b = {0}; b.n = 1; b.id[0] = id; to_leg(e, &b, t); }
}
static double when_take(double t) { return t + 2.5 / 60; }
static void serve(int h, int q, double t) { T[q].gotcar = t; if (counted(q) && tf) fprintf(tf, "L %d %.3f %.3f\n", q, t * 60, when_take(t) * 60); inbound[T[q].to]++; leave(q, when_take(t)); (void)h; }
static void send_empty(int g, int h, double t) { idle[g]--; coming[h]++; int id = newtrip(g, h, 0, t); T[id].gotcar = t; leave(id, t); }
static int nearest(int h, int mode) { int best = -1; for (int g = 0; g < HUBS; g++) if (g != h && (mode ? qh[g] > coming[g] : idle[g] > 0) && (best < 0 || dist[g][h] < dist[best][h])) best = g; return best; }
static int ratecmp(const void *a, const void *b) { int x = *(int *)a, y = *(int *)b; return T[x].to != T[y].to ? T[x].to - T[y].to : x - y; }
static void acc(double mi, int cars, int unit, double fast, int id0) { /* cars roll mi miles in a unit of `unit` cars */
  if (mi <= 0) return; (void)id0; m_all += mi * cars; m_drag += mi * cars * drag_share(unit) * fast; if (unit > 1) { m_lock += mi * cars; m_str += mi * cars * unit; } }
static void key(int id, double t, int e, double mi, const char *st, int si) { if (tf) { double L = LEG[e / 2].mi + LEG[e / 2].link; double off = ((LEG[e/2].at == 1 && !(e & 1)) || (LEG[e/2].at == 2 && (e & 1))) ? LEG[e/2].link : 0; double s = (off + mi) / L; if (mi < 0) s = 0; if (mi > 1e8) s = 1; fprintf(tf, "K %d %.3f %d %.4f %s %d\n", id, t * 60, e / 2, e & 1 ? 1 - s : s, st, si); } }

int main(int argc, char **argv) {
  char *bfile = 0, *jfile = 0; for (int i = 1; i < argc; i++) { if (!strncmp(argv[i], "brk=", 4)) bfile = argv[i] + 4; if (!strncmp(argv[i], "log=", 4)) jfile = argv[i] + 4; } if (bfile) { FILE *f = fopen(bfile, "r"); int e; double a, b, c; while (fscanf(f, "%d %lf %lf %lf", &e, &a, &b, &c) == 4) if (bn_[e] < BMAX) { int k = bn_[e]++; bt[e][k] = a; bl[e][k] = b; bx[e][k] = c; } fclose(f); } if (jfile) jf = fopen(jfile, "w");
  for (int i = 1; i < argc; i++) { char *v = strchr(argv[i], '='); if (!v) continue; *v++ = 0; char *k = argv[i];
#define D(x) if (!strcmp(k, #x)) x = atof(v);
#define I(x) if (!strcmp(k, #x)) x = atoi(v);
    D(boxes) D(days) D(fleet) D(slot) D(imb) D(rush) D(dexp) D(GAP) D(LINKMPH) D(LINKX) D(LINKWAIT) D(blockh) D(blockat) D(flowx) D(joinmi) D(splitmi) D(trainlen) D(chaseto) D(DW) I(seed) I(named) I(blockleg) I(blockdir) I(keepthru) I(i71only) I(oldlegs)
    if (!strcmp(k, "trips")) trips = v; }
  if (oldlegs) { double o[5] = {72,55,16,38,62}; for (int i = 0; i < 5; i++) { LEG[3 + i].mi = o[i]; LEG[3 + i].link = 0; LEG[3 + i].at = 0; } }
  rs[0] = 88172645463325252ULL + 7919ULL * seed; rs[1] = 1234567ULL + 104729ULL * seed; for (int i = 0; i < 20; i++) rnd();
  t0 = 24; t1 = 24 * (1 + days); if (blockh > 0) { blk_e = blockleg * 2 + blockdir; blk0 = 24 + blockat; blk1 = blk0 + blockh; }
  for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) { dist[i][j] = i == j ? 0 : 1e9; nxt[i][j] = j; }
  for (int e = 0; e < LEGS; e++) { int a = LEG[e].a, b = LEG[e].b; dist[a][b] = dist[b][a] = LEG[e].mi + LEG[e].link; dl[a][b] = 2 * e; dl[b][a] = 2 * e + 1; }
  for (int k = 0; k < HUBS; k++) for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) if (dist[i][k] + dist[k][j] < dist[i][j] - 1e-9) { dist[i][j] = dist[i][k] + dist[k][j]; nxt[i][j] = nxt[i][k]; }
  double tot = 0;
  if (named) { /* factory-planner/demand.csv, boxes a day */
    w[0][4] = 26.7; w[7][4] = 26.7; w[11][8] = 24.4; w[3][0] = 7.6; w[4][10] = 6.1; w[4][8] = .8;
  } else for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) if (i != j && dist[i][j] >= 40) {
    if (i71only && ((i > 6 || j > 6) || i == 1 || j == 1)) continue;
    int bi = PULL[i] > .6, bj = PULL[j] > .6; /* big cities take in more than they send, factory towns the other way. Guess */
    w[i][j] = PULL[i] * PULL[j] / pow(dist[i][j], dexp) * (bi ? 1 - imb : 1 + imb) * (bj ? 1 + imb : 1 - imb); }
  double line = 0, link = 0, road = 0; double cdf[HUBS * HUBS];
  for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) tot += w[i][j];
  double run = 0;
  for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) { double f = w[i][j] / tot; run += f; cdf[i * HUBS + j] = run; if (!f) continue; outrate[i] += f * boxes; inrate[j] += f * boxes;
    double lk = 0; int a = i; while (a != j) { lk += LEG[dl[a][nxt[a][j]] / 2].link; a = nxt[a][j]; } link += f * lk; line += f * (dist[i][j] - lk);
    double dy = (LAT[i] - LAT[j]) * 69.05, dx = (LON[i] - LON[j]) * 69.17 * cos((LAT[i] + LAT[j]) / 2 * M_PI / 180); road += f * fmin(1.18 * sqrt(dx * dx + dy * dy), dist[i][j]); }
  /* the boxes */
  double top = 0; for (int h = 0; h < 24; h++) top = fmax(top, shape(h));
  int N = (int)(boxes * (days + 2) + .5);
  for (int i = 0; i < N; i++) { double t; do t = rnd() * 24 * (days + 2); while (rnd() * top > shape(t)); double r = rnd(); int k = 0; while (cdf[k] < r && k < HUBS * HUBS - 1) k++; int id = newtrip(k / HUBS, k % HUBS, 1, t); T[id].plan = t + 5 / 60. + plan_h(k / HUBS, k % HUBS); push(t, READY, id); }
  double left = fleet; for (int h = 0; h < HUBS; h++) { idle[h] = (int)(fleet * outrate[h] / boxes); left -= idle[h]; } idle[4] += (int)left;
  for (int e = 0; e < E; e++) last[e] = -1;
  if (slot > 0) for (double t = slot / 60; t < 24 * (days + 2) + 12; t += slot / 60) push(t, SLOT, 0);
  for (double t = .5; t < 24 * (days + 2); t += .5) push(t, PLAN, 0);
  if (trips) tf = fopen(trips, "w");
  long done = 0, ontime = 0, late30 = 0, cw15 = 0, nn = 0; double hrs = 0, carwait = 0, junc = 0, worst = 0; int nst = (int)(24 * (days + 2) * 4) + 400; int *stand = calloc(HUBS * nst, sizeof(int)), *move = calloc(nst, sizeof(int));
  long splits = 0, cinn = 0, bn_all = 0, bn_ok = 0;
  while (hn) { Event ev = pop(); double t = ev.t;
    if (ev.kind == READY) { int h = T[ev.a].from; if (idle[h] > 0) { idle[h]--; serve(h, ev.a, t); }
      else { if (qhead[h] + qh[h] == qcap[h]) Q[h] = realloc(Q[h], (qcap[h] = qcap[h] ? 2 * qcap[h] : 256) * sizeof(int)); Q[h][qhead[h] + qh[h]++] = ev.a; if (qh[h] > coming[h]) { int g = nearest(h, 0); if (g >= 0) send_empty(g, h, t); } }
    } else if (ev.kind == FREE) { int h = ev.a; if (qh[h] > 0) { int q = Q[h][qhead[h]++]; qh[h]--; serve(h, q, t); } else { idle[h]++; int g = nearest(h, 1); if (g >= 0) send_empty(h, g, t); }
    } else if (ev.kind == PLAN) { /* every half hour: send spare cars ahead of the need of the next 3 hours */
      double f3 = 0; for (int k = 0; k < 6; k++) f3 += shape(t + k * .5) / 48; double have[HUBS], need[HUBS];
      for (int h = 0; h < HUBS; h++) { double x = outrate[h] * f3; need[h] = x + 1.6 * sqrt(x); have[h] = idle[h] + coming[h] + inbound[h] * .8 - qh[h]; }
      for (int h = 0; h < HUBS; h++) while (have[h] < need[h] - .999) { int best = -1; for (int g = 0; g < HUBS; g++) if (g != h && idle[g] > 0 && have[g] > need[g] + 1 && (best < 0 || dist[g][h] < dist[best][h])) best = g; if (best < 0) break; send_empty(best, h, t); have[best]--; have[h]++; }
    } else if (ev.kind == SLOT) { for (int e = 0; e < E; e++) if (wait_n[e]) { qsort(wait_id[e], wait_n[e], sizeof(int), ratecmp); for (int i = 0; i < wait_n[e]; i += (int)trainlen) { Str b = {0}; b.n = (int)fmin(trainlen, wait_n[e] - i); memcpy(b.id, wait_id[e] + i, b.n * sizeof(int)); if (jf && t >= t0 && t < t1) fprintf(jf, "%.6f %d -1 %d %d\n", t, e & 1 ? LEG[e / 2].b : LEG[e / 2].a, e, b.n); to_leg(e, &b, t); } wait_n[e] = 0; }
    } else if (ev.kind == ENTER) { Str b = block[ev.a]; enter(b.e, b, t);
    } else { /* a string reaches the junction at the end of leg e */
      Str s = S[ev.a]; int e = s.e, h = e & 1 ? LEG[e / 2].a : LEG[e / 2].b; double L = LEG[e / 2].mi; if (last[e] == ev.a) last[e] = -1;
      int go[CAP], bs[CAP], bn = 0; for (int i = 0; i < s.n; i++) { go[i] = T[s.id[i]].to == h ? -1 : dl[h][nxt[h][T[s.id[i]].to]]; if (!i || go[i] != go[i - 1] || go[i] < 0 || !keepthru) { bs[bn++] = i; } }
      /* ports: cars that stop here are let go one by one, but share one opening of the switch when they are next to each other */
      int meas = t >= t0 && t < t1; double tail = bn > 1 ? splitmi : 0, Lm = L - tail;
      if (meas) { int cum = 0; double prev = 0; for (int g = 0; g < s.groups; g++) { if (g) { acc(fmin(s.gc[g], L), s.gn[g], s.gn[g], (CHASE / CRUISE) * (CHASE / CRUISE), 0); double c = fmin(s.gc[g], Lm); /* chasers catch in order */ if (c > prev) { acc(c - prev, cum, cum, 1, 0); prev = c; } } cum += s.gn[g]; } acc(Lm - prev, cum, cum, 1, 0);
        for (int b = 0; b < bn; b++) { int n = (b + 1 < bn ? bs[b + 1] : s.n) - bs[b]; acc(tail, n, n, 1, 0); }
        for (int i = 0; i < s.n; i++) { if (T[s.id[i]].full) { m_full += L; if (e / 2 >= 3 && e / 2 <= 7) m_71 += L; } else m_empty += L; m_link += LEG[e / 2].link; } splits += bn - 1; cinn++; }
      if (s.held > 0) heldcars += s.n;
      if (tf) { double arr0 = s.lead; int i = 0; for (int g = 0; g < s.groups; g++) for (int k = 0; k < s.gn[g]; k++, i++) { int id = s.id[i]; double c = s.gc[g], ent = g ? s.lead + c / CRUISE - c / CHASE : arr0; int lone = s.gn[g] == 1; int linkfirst = (LEG[e/2].at == 1 && !(e & 1)) || (LEG[e/2].at == 2 && (e & 1));
          if (linkfirst) key(id, ent - linkh(e), e, -1, lone ? "alone" : "locked", lone ? -1 : ev.a);
          key(id, ent, e, 0, g ? "catching" : (s.gn[0] > 1 ? "locked" : "alone"), g || s.gn[0] == 1 ? -1 : ev.a);
          double lk = g ? c : s.gn[0] == 1 && s.groups > 1 ? s.gc[1] : -1; if (lk >= 0 && c <= lk) key(id, s.lead + lk / CRUISE, e, lk, "locked", ev.a);
          if (bn > 1) key(id, s.lead + Lm / CRUISE, e, Lm, "splitting", ev.a); if (LEG[e/2].at && !linkfirst) key(id, s.lead + L / CRUISE, e, L, bn > 1 || s.n == 1 ? "alone" : "locked", bn > 1 || s.n == 1 ? -1 : ev.a); } }
      int b = 0; double lastst = t; while (b < bn) { int i0 = bs[b], b2 = b + 1; if (go[i0] < 0) while (b2 < bn && go[bs[b2]] < 0) b2++; int i1 = b2 < bn ? bs[b2] : s.n, n = i1 - i0;
        double st = fmax(lastst, in_free[e]), svc = (GAP + n * CARFT / 66) / 3600; in_free[e] = st + svc; if (meas) { in_q[e] += st - t; qi[e]++; blocks_in[e]++; in_busy[e] += svc; if (st - t > worst_in[e]) worst_in[e] = st - t; }
        if (jf && meas) fprintf(jf, "%.6f %d %d %d %d\n", t, h, e, go[i0], n);
        if (go[i0] < 0) for (int i = i0; i < i1; i++) { int id = s.id[i]; double end = T[id].full ? st + 2.5 / 60 : st; key(id, t, e, 1e9, T[id].full ? "unloading" : "alone", -1); if (tf) fprintf(tf, "U %d %.3f %d %d %d\n", id, end * 60, T[id].from, T[id].to, T[id].full);
            if (T[id].full) { inbound[h]--; push(end, FREE, h); if (counted(id)) { double late = end - T[id].plan; done++; hrs += end - T[id].ready; carwait += T[id].gotcar - T[id].ready; if (late <= 1) ontime++; if (late <= .5) late30++; if (late > worst) worst = late; if (blk_e >= 0) { int a = T[id].from, on = 0; while (a != h) { int q = dl[a][nxt[a][h]]; if (q == blk_e) on = 1; a = nxt[a][h]; } if (on) { bn_all++; bn_ok += late <= 1; } } if (T[id].gotcar - T[id].ready <= .25) cw15++; }
              for (int q = (int)ceil(end * 4); q <= (int)((end + DW) * 4) && q < nst; q++) stand[h * nst + q]++; double g = T[id].gotcar; for (int q = (int)ceil(fmax(0, T[id].ready - DW) * 4); q <= (int)(g * 4) && q < nst; q++) stand[T[id].from * nst + q]++;
              }
            else { coming[h]--; push(st, FREE, h); } for (int q = (int)ceil(T[id].gotcar * 4); q <= (int)(end * 4) && q < nst; q++) move[q]++; }
        else { Str c = {0}; c.n = n; memcpy(c.id, s.id + i0, n * sizeof(int)); to_leg(go[i0], &c, st); }
        lastst = st; b = b2; }
    }
  }
  if (tf) { for (int i = 0; i < nT; i++) if (T[i].gotcar > 0) fprintf(tf, "T %d %d %d %d\n", i, T[i].from, T[i].to, T[i].full); fclose(tf); }
  int pm = 0; for (int q = (int)(t0 * 4); q < (int)(t1 * 4); q++) if (move[q] > pm) pm = move[q];
  double sp = 0; double hs[HUBS]; for (int h = 0; h < HUBS; h++) { int m = 0; for (int q = (int)(t0 * 4); q < (int)(t1 * 4); q++) if (stand[h * nst + q] > m) m = stand[h * nst + q]; hs[h] = m; sp += m; } int s1 = 0; for (int q = (int)(t0 * 4); q < (int)(t1 * 4); q++) { int m = 0; for (int h = 0; h < HUBS; h++) m += stand[h * nst + q]; if (m > s1) s1 = m; }
  printf("{\"boxes\":%.0f,\"slot\":%.0f,\"fleet\":%.0f,\"line_mi\":%.1f,\"link_mi\":%.2f,\"road_mi\":%.1f,\"locked\":%.4f,\"string\":%.2f,\"drag\":%.4f,\"i71\":%.4f,\"empty\":%.4f,\"hours\":%.3f,\"within_hour\":%.4f,\"within_30\":%.4f,\"car_in_15\":%.4f,\"worst_late_h\":%.2f,\"peak_moving\":%d,\"stands_by_hub\":%.0f,\"stands_pooled\":%d,\"held_cars\":%d,\"held_strings\":%d,\"done\":%ld,\"on_track\":%ld,\"on_track_ok\":%ld,", boxes, slot, fleet, line, link, road, m_lock / m_all, m_str / (m_lock + 1e-9), m_drag / m_all, m_71 / m_full, m_empty / m_full, hrs / done, (double)ontime / done, (double)late30 / done, (double)cw15 / done, worst, pm, sp, s1, heldcars, heldstr, done, bn_all, bn_ok);
  printf("\"hubs\":["); for (int h = 0; h < HUBS; h++) printf("%s[\"%s\",%.0f,%.0f,%.0f]", h ? "," : "", HUB[h], outrate[h], inrate[h], hs[h]);
  printf("],\"legs\":["); for (int e = 0; e < E; e++) { int a = e & 1 ? LEG[e / 2].b : LEG[e / 2].a, b = e & 1 ? LEG[e / 2].a : LEG[e / 2].b; printf("%s[%d,\"%s\",\"%s\",%.0f,%.3f,%.1f,%.1f,%.3f,%.1f,%.1f]", e ? "," : "", e / 2, HUB[a], HUB[b], flow[e] / (days + 2), out_busy[e] / (24 * days), qn[e] ? out_q[e] / qn[e] * 60 : 0, worst_out[e] * 60, in_busy[e] / (24 * days), qi[e] ? in_q[e] / qi[e] * 60 : 0, worst_in[e] * 60); }
  printf("],\"rrheld\":%ld,\"rrheldh\":%.1f}\n", rrheld, rrheldh); if (jf) fclose(jf); return 0;
}
