/* Traffic engineer, December 25, 2026: work/lead/day/day.c with one switch more, and room for more paths through one junction. badslot=20: groups leave every 20 minutes only from the minute a track is shut until badafter hours
 * after it opens again, and every day from busyfrom to busyto o'clock; at all other times every `slot` minutes. With badslot left out it gives day.c's answers exactly. Build: bash ../lead/cc.sh day_own.c day_own.js, from this folder
 * The lead's copy for the moving map: work/traffic-new/traffic_new.c with the trip writer of work/traffic-engineer/traffic.c put back. Build: bash work/lead/cc.sh day.c day.js, from this folder
 * Ohio Swarm Line: one-car-at-a-time traffic model that runs a real list of trips. Traffic engineer, December 25, 2026.
 * Build: bash work/lead/cc.sh traffic_new.c traffic_new.js   (from this folder)
 * Run:   node traffic_new.js net=FILE key=value ...   (prints one JSON line; traffic_new.py writes FILE and drives it)
 *
 * A changed copy of work/traffic-engineer/traffic.c. Same cars, same rush hour, same 10-minute groups, same hunt for empty cars.
 * With every new switch off it gives that model's numbers (traffic_new.py checks this first). What is new:
 *   - stops, tracks and trips come from FILE, not from city size. Each flow has its own hours and its own time at a stand
 *   - flat=1: the settled junction rule. A group waits only if its path touches a path in use, all on one level, 26.5 s plus its
 *     length each. Groups on one track keep their order. flat=0 is the old way: one queue where a track comes in, one where it goes out
 *   - the sea line: a car comes in with its box, drops it, and goes straight back to the sea line. Those cars are counted apart
 *   - hills: each track may have a worst hill, where strings need a bigger gap. They queue on the track before it
 *   - room used on every track in every hour, stands and slides at every stop, waits at every junction
 * Left out, as before: breakdowns, weather, a queue so long it blocks the next junction, a stop's own yard tracks. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
enum { MH = 48, ML = 48, MP = 400, CAP = 10, E = 2 * ML, PORT = ML, MF = 8192, CLS = 6 };   /* MP: most paths through one junction; day.c stops at 48, too few for a park gate with eight doors */
static const double CRUISE = 45, CARFT = 43.67;
static int HUBS, LEGS, SEA = -1, spare = 0;
static char HUB[MH][48]; static double LON[MH], LAT[MH];
/* mi = miles on our line. link = miles of borrowed track past the end of the line; at = 1 when the link is at town a, 2 at town b */
static struct { int a, b; double mi, link; int at, first; } LEG[ML];
typedef struct { int from, to, shape, cls; double rate, dwo, dwd; } Flow; static Flow F[MF]; static int nF; static double cdf[MF];
/* share of the day's boxes ready in each hour, times 24. Adds to 24, busiest 2.5. Guess, from work/traffic-engineer/traffic.c */
static const double DAYSHAPE[24] = {.2,.2,.2,.2,.2,.6,1.4,2.2,2.5,2.1,1.7,1.5,1.4,1.5,1.6,1.6,1.4,1.0,.7,.5,.4,.3,.3,.3};

static double boxes, days = 3, fleet = 2000, slot = 10, rush = 1, GAP = 26.5, LINKMPH = 20, LINKX = 1.25, LINKWAIT = 10, blockh = 0, blockat = 8, trainlen = CAP, splitmi = 1.8, stopmin = 0, badslot = 0, badafter = 4, busyfrom = 0, busyto = 0;
static int seed = 1, blockleg = 5, blockdir = 0, flat = 1, fifo = 1, byexit = 0, stagger = 0; static char *net = 0, *trips = 0; static FILE *tf = 0;

static unsigned long long rs[2];
static double rnd(void) { unsigned long long x = rs[0], y = rs[1]; rs[0] = y; x ^= x << 23; rs[1] = x ^ y ^ (x >> 17) ^ (y >> 26); return ((rs[1] + y) >> 11) * (1.0 / 9007199254740992.0); }

typedef struct { double t; int kind, a; } Event;            /* times in hours */
enum { READY, ARRIVE, FREE, SLOT, PLAN, ENTER, HOME };
static Event *hp; static int hn, hcap;
static void push(double t, int kind, int a) {
  if (hn == hcap) hp = realloc(hp, (hcap = hcap ? 2 * hcap : 4096) * sizeof *hp);
  int i = hn++; while (i && hp[(i - 1) / 2].t > t) { hp[i] = hp[(i - 1) / 2]; i = (i - 1) / 2; } hp[i] = (Event){t, kind, a};
}
static Event pop(void) { Event top = hp[0], last = hp[--hn]; int i = 0; for (;;) { int c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && hp[c + 1].t < hp[c].t) c++; if (hp[c].t >= last.t) break; hp[i] = hp[c]; i = c; } hp[i] = last; return top; }

typedef struct { int from, to, full, flow, sea; double ready, plan, gotcar; } Trip;   /* a loaded box, or an empty move (flow -1) */
static Trip *T; static int nT, capT;
static int newtrip(int f, int t, int full, double ready, int flow) { if (nT == capT) T = realloc(T, (capT = capT ? 2 * capT : 8192) * sizeof *T); T[nT] = (Trip){f, t, full, flow, 0, ready, 0, 0}; return nT++; }
typedef struct { int n, id[CAP], e; double lead, arrive, held, hill; } Str;  /* a string on a leg */
static Str *S; static int nS, capS; static Str *block; static int nB, capB;   /* groups waiting to enter a leg (Str reused) */

static double dist[MH][MH]; static int nxt[MH][MH], dl[MH][MH];
static double out_free[E], in_free[E]; static long flow[E], strs[E]; static double room[E][24];
/* the worst hill on each track: gap in s that strings must keep there, miles from the start of the track, speed there in mph, minutes lost by that speed */
static struct { double gap, at, mph, slow, freeat, sum, max; long n; } HILL[E];
static double jsum[MH], jmax[MH], jbusy[MH][24]; static long jcnt[MH], jlate[MH]; static int jh[MH][24];
static int last[E], wait_n[E], *wait_id[E], wait_cap[E];
static int idle[MH], coming[MH], inbound[MH], qh[MH], *Q[MH], qhead[MH], qcap[MH];
static double outrate[MH], inrate[MH], need30[MH][48]; static double t0, t1;    /* only trips ready between t0 and t1 are counted */
static double m_all, m_lock, m_str, m_drag, m_full, m_first, m_empty, m_seaback; static double blk0 = -1, blk1 = -1, blk_free, blk_free2; static int blk_e = -1, blk_e2 = -1;   /* blockdir=2 shuts both tracks: a fire or a crash closes both, not one */ static int heldcars, heldstr;
static int seanow, seamax; static long slidein[MH][24], slideout[MH][24];

static double drag_share(double k) { return k <= 1 ? 1 : k == 2 ? .65 : (1.3 + (k - 2) * .3) / k; }
static int counted(int id) { return T[id].ready >= t0 && T[id].ready < t1; }
static int inday(double t) { return t >= t0 && t < t1; }
static int hr(double t) { return (int)fmod(t, 24); }
static double headway(int e, int n) { return HILL[e].gap > 0 ? (HILL[e].gap + n * CARFT / (HILL[e].mph * 22 / 15)) / 3600 : (GAP + n * CARFT / 66) / 3600; }   /* hours one string of n cars takes up on track e */
static double linkh(int e) { return LEG[e / 2].link > 0 ? LEG[e / 2].link * LINKX / LINKMPH + LINKWAIT / 60 : 0; }
static double plan_h(int a, int b) { double h = 0; while (a != b) { int e = dl[a][nxt[a][b]]; h += LEG[e / 2].mi / CRUISE + linkh(e); a = nxt[a][b]; } return h; }
static double shape(double t) { double h = fmod(t, 24); return fmax(0, 1 + (DAYSHAPE[(int)h] - 1) * rush); }
static double shapef(int s, double t) { return s == 0 ? shape(t) : s == 1 ? 1 : s == 2 ? shape(t + 12) : (int)fmod(t, 24) == s - 100 ? 24 : 0; } /* 1 = steady, 2 = rush 12 h later, 100+h = all in hour h */

/* ---- a junction on one level: which paths touch ---- */
typedef struct { int il, ol, bridge, n, cap; long cnt; double pi, po, (*r)[2], use[24]; } Path;
static Path PT[MH][MP]; static int nPT[MH]; static double ANG[MH][ML + 1]; static int BR[256][3], nBR; static double *tmp; static int tmpcap; static double inlast[E];
static double turn(double x) { x = fmod(x, 2 * M_PI); return x < 0 ? x + 2 * M_PI : x; }
static void geometry(int h) {      /* legs lie on a circle in their real directions; the port sits in the widest gap */
  double a[ML]; int n = 0; for (int l = 0; l < LEGS; l++) if (LEG[l].a == h || LEG[l].b == h) { int o = LEG[l].a == h ? LEG[l].b : LEG[l].a; ANG[h][l] = atan2(LAT[o] - LAT[h], (LON[o] - LON[h]) * .76); a[n++] = turn(ANG[h][l]); }
  double best = -1; for (int i = 0; i < n; i++) { double g = 2 * M_PI; for (int j = 0; j < n; j++) if (j != i) { double d = turn(a[j] - a[i]); if (d < g) g = d; } if (g > best) { best = g; ANG[h][PORT] = a[i] + g / 2; } }
}
static int crosses(double a, double b, double c, double d) { if (a > b) { double x = a; a = b; b = x; } return (a < c && c < b) != (a < d && d < b); }
static int cmpiv(const void *x, const void *y) { double a = *(double *)x, b = *(double *)y; return (a > b) - (a < b); }
static Path *path(int h, int il, int ol) {
  for (int k = 0; k < nPT[h]; k++) if (PT[h][k].il == il && PT[h][k].ol == ol) return &PT[h][k];
  Path *p = &PT[h][nPT[h]++]; if (nPT[h] > MP) { fprintf(stderr, "too many paths\n"); exit(1); }
  *p = (Path){il, ol, 0, 0, 0, 0, turn(ANG[h][il] + .05), turn(ANG[h][ol] - .05), 0, {0}};    /* keep right */
  for (int k = 0; k < nBR; k++) if (BR[k][0] == h && (BR[k][1] == il || BR[k][1] == -2) && (BR[k][2] == ol || BR[k][2] == -2)) p->bridge = 1;
  return p;
}
/* the first opening at or after t that is long enough. Old bookings are dropped as time passes */
static double take(int h, int il, int ol, double t, double svc, double now) {
  Path *p = path(h, il, ol); int n = 0;
  for (int k = 0; k < nPT[h]; k++) { Path *q = &PT[h][k]; if (!(q == p || q->il == il || q->ol == ol || (!q->bridge && !p->bridge && crosses(p->pi, p->po, q->pi, q->po)))) continue;
    int m = 0; for (int i = 0; i < q->n; i++) if (q->r[i][1] > now) { q->r[m][0] = q->r[i][0]; q->r[m++][1] = q->r[i][1]; } q->n = m;
    for (int i = 0; i < q->n; i++) if (q->r[i][1] > t) { if (n == tmpcap) tmp = realloc(tmp, 2 * sizeof(double) * (tmpcap = tmpcap ? 2 * tmpcap : 256)); tmp[2 * n] = q->r[i][0]; tmp[2 * n++ + 1] = q->r[i][1]; } }
  qsort(tmp, n, 2 * sizeof(double), cmpiv); double st = t; for (int i = 0; i < n; i++) { if (tmp[2 * i] - st >= svc - 1e-12) break; if (tmp[2 * i + 1] > st) st = tmp[2 * i + 1]; }
  if (p->n == p->cap) p->r = realloc(p->r, (p->cap = p->cap ? 2 * p->cap : 64) * sizeof *p->r); p->r[p->n][0] = st; p->r[p->n++][1] = st + svc; if (inday(now)) { p->cnt++; p->use[hr(now)] += svc; } return st;
}
static void note(int h, double t, double st, double svc) { if (inday(t)) { double w = st - t; jsum[h] += w; jcnt[h]++; if (w > jmax[h]) jmax[h] = w; if (w > 5 / 60.) jlate[h]++; jh[h][hr(t)]++; jbusy[h][hr(t)] += svc; } }

static void enter(int e, Str b, double t) {              /* group b rolls onto leg e at time t */
  double L = LEG[e / 2].mi, extra = linkh(e); int d = e & 1, linkfirst = (LEG[e / 2].at == 1 && !d) || (LEG[e / 2].at == 2 && d);
  double on = linkfirst ? t + extra : t;                 /* when it reaches our own line */
  flow[e] += b.n; strs[e]++; if (inday(t)) room[e][hr(t)] += headway(e, b.n);
  if (nS == capS) S = realloc(S, (capS = capS ? 2 * capS : 4096) * sizeof *S);
  Str *s = &S[nS]; *s = b; s->e = e; s->lead = on; s->held = s->hill = 0;
  if (HILL[e].gap > 0) { double pass = on + HILL[e].at / CRUISE, go = fmax(pass, HILL[e].freeat), w = go - pass; HILL[e].freeat = go + headway(e, b.n); s->hill = w + HILL[e].slow / 60; if (inday(t)) { HILL[e].sum += w; HILL[e].n++; if (w > HILL[e].max) HILL[e].max = w; } }   /* strings queue before the hill, not at the junction */
  if (e == blk_e || e == blk_e2) { double *fr = e == blk_e ? &blk_free : &blk_free2, pass = on + L / 2 / CRUISE + s->hill; if (pass >= blk0 && pass < fmax(blk1, *fr)) { double go = fmax(blk1, *fr); s->held = go - pass; *fr = go + headway(e, (int)trainlen); heldstr++; } }
  s->arrive = on + L / CRUISE + s->held + s->hill + (linkfirst ? 0 : extra);
  push(s->arrive, ARRIVE, nS); last[e] = nS++;
}
static void start(int e, Str *b, double st) { if (nB == capB) block = realloc(block, (capB = capB ? 2 * capB : 4096) * sizeof *block); block[nB] = *b; block[nB].e = e; push(st, ENTER, nB++); }
static void to_leg(int e, Str *b, double t, double now) {   /* a group leaves the port for leg e (or, the old way, any group queues for the way out) */
  double svc = (GAP + b->n * CARFT / 66) / 3600, st; int h = e & 1 ? LEG[e / 2].b : LEG[e / 2].a;
  if (flat) st = take(h, PORT, e / 2, t, svc, now); else { st = fmax(t, out_free[e]); out_free[e] = st + svc; }
  note(h, t, st, svc); start(e, b, st);
}
static void leave(int id, double t) {                    /* a car is loaded (or empty) and starts out */
  int e = dl[T[id].from][nxt[T[id].from][T[id].to]];
  if (slot > 0) { if (wait_n[e] == wait_cap[e]) wait_id[e] = realloc(wait_id[e], (wait_cap[e] = wait_cap[e] ? 2 * wait_cap[e] : 64) * sizeof(int)); wait_id[e][wait_n[e]++] = id; }
  else { Str b = {0}; b.n = 1; b.id[0] = id; to_leg(e, &b, t, t); }
}
static void serve(int q, double t) { T[q].gotcar = t; if (tf && counted(q)) fprintf(tf, "L %d %.3f %.3f\n", q, t * 60, t * 60 + 2.5); inbound[T[q].to]++; if (inday(t)) slideout[T[q].from][hr(t)]++; leave(q, t + 2.5 / 60); }
static void send_empty(int g, int h, double t) { idle[g]--; coming[h]++; int id = newtrip(g, h, 0, t, -1); T[id].gotcar = t; leave(id, t); }
static int nearest(int h, int mode) { int best = -1; for (int g = 0; g < HUBS; g++) if (g != h && g != SEA && (mode ? qh[g] > coming[g] : idle[g] > 0) && (best < 0 || dist[g][h] < dist[best][h])) best = g; return best; }
static int turnoff(int id) { return dl[T[id].from][nxt[T[id].from][T[id].to]]; }
/* order inside a departing group: by town, as before. byexit=1: by where the way parts at the next junction, then by town */
static int exitkey(int id) { int h = nxt[T[id].from][T[id].to]; return T[id].to == h ? -1 : dl[h][nxt[h][T[id].to]]; }
static int ratecmp(const void *a, const void *b) { int x = *(int *)a, y = *(int *)b; if (byexit) { int p = exitkey(x), q = exitkey(y); if (p != q) return p - q; } return T[x].to != T[y].to ? T[x].to - T[y].to : x - y; }
static void acc(double mi, int cars, int unit) { if (mi <= 0) return; m_all += mi * cars; m_drag += mi * cars * drag_share(unit); if (unit > 1) { m_lock += mi * cars; m_str += mi * cars * unit; } }
/* one line for the moving map: car id, minute, track, how far along it (0 to 1), what it is doing, which string */
static int linkfirst_(int e) { return (LEG[e / 2].at == 1 && !(e & 1)) || (LEG[e / 2].at == 2 && (e & 1)); }
static void key(int id, double t, int e, double mi, const char *st, int si) { if (!tf) return; double L = LEG[e / 2].mi + LEG[e / 2].link, s = mi < 0 ? 0 : mi > 1e8 ? 1 : ((linkfirst_(e) ? LEG[e / 2].link : 0) + mi) / L; fprintf(tf, "K %d %.3f %d %.4f %s %d\n", id, t * 60, e / 2, e & 1 ? 1 - s : s, st, si); }
static void readnet(void) {
  FILE *f = fopen(net, "r"); char l[512]; if (!f) { fprintf(stderr, "no net file\n"); exit(1); }
  while (fgets(l, sizeof l, f)) { int a, b, c, d; double x, y, z, w; char nm[64];
    if (l[0] == 'H' && sscanf(l, "H %lf %lf %d %47[^\r\n]", &x, &y, &a, nm) == 4) { LON[HUBS] = x; LAT[HUBS] = y; if (a == 1) SEA = HUBS; if (a == 2) spare = HUBS; strcpy(HUB[HUBS++], nm); }
    else if (l[0] == 'L' && sscanf(l, "L %d %d %lf %lf %d %d", &a, &b, &x, &y, &c, &d) == 6) { LEG[LEGS].a = a; LEG[LEGS].b = b; LEG[LEGS].mi = x; LEG[LEGS].link = y; LEG[LEGS].at = c; LEG[LEGS++].first = d; }
    else if (l[0] == 'F' && sscanf(l, "F %d %d %lf %d %lf %lf %d", &a, &b, &x, &c, &y, &z, &d) == 7) { if (nF == MF) exit(1); F[nF++] = (Flow){a, b, c, d, x, y, z}; }
    else if (l[0] == 'G' && sscanf(l, "G %d %d %lf %lf %lf %lf", &a, &b, &x, &y, &z, &w) == 6) { int e = 2 * a + b; HILL[e].gap = x; HILL[e].at = y; HILL[e].mph = z; HILL[e].slow = w; }     /* the worst hill on track a, way b (0 = a to b) */
    else if (l[0] == 'X' && sscanf(l, "X %d %d %d", &a, &b, &c) == 3) { BR[nBR][0] = a; BR[nBR][1] = b == -1 ? PORT : b; BR[nBR++][2] = c == -1 ? PORT : c; } }  /* path b to c at stop a has its own bridge; -1 port, -2 any */
  fclose(f);
}

int main(int argc, char **argv) {
  for (int i = 1; i < argc; i++) { char *v = strchr(argv[i], '='); if (!v) continue; *v++ = 0; char *k = argv[i];
#define D(x) if (!strcmp(k, #x)) x = atof(v);
#define I(x) if (!strcmp(k, #x)) x = atoi(v);
    D(days) D(fleet) D(slot) D(rush) D(GAP) D(LINKMPH) D(LINKX) D(LINKWAIT) D(blockh) D(blockat) D(trainlen) D(splitmi) D(stopmin) D(badslot) D(badafter) D(busyfrom) D(busyto) I(seed) I(blockleg) I(blockdir) I(flat) I(fifo) I(byexit) I(stagger)
    if (!strcmp(k, "net")) net = v; if (!strcmp(k, "trips")) trips = v; }
  readnet(); if (trips) tf = fopen(trips, "w");
  rs[0] = 88172645463325252ULL + 7919ULL * seed; rs[1] = 1234567ULL + 104729ULL * seed; for (int i = 0; i < 20; i++) rnd();
  t0 = 24; t1 = 24 * (1 + days); if (blockh > 0) { blk_e = blockleg * 2 + (blockdir == 2 ? 0 : blockdir); if (blockdir == 2) blk_e2 = blk_e + 1; blk0 = 24 + blockat; blk1 = blk0 + blockh; }
  for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) { dist[i][j] = i == j ? 0 : 1e9; nxt[i][j] = j; }
  for (int e = 0; e < LEGS; e++) { int a = LEG[e].a, b = LEG[e].b; dist[a][b] = dist[b][a] = LEG[e].mi + LEG[e].link; dl[a][b] = 2 * e; dl[b][a] = 2 * e + 1; }
  for (int k = 0; k < HUBS; k++) for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) if (dist[i][k] + dist[k][j] < dist[i][j] - 1e-9) { dist[i][j] = dist[i][k] + dist[k][j]; nxt[i][j] = nxt[i][k]; }
  for (int h = 0; h < HUBS; h++) geometry(h);
  double run = 0, line = 0; for (int k = 0; k < nF; k++) { boxes += F[k].rate; if (dist[F[k].from][F[k].to] > 1e8) { fprintf(stderr, "no way from %s to %s\n", HUB[F[k].from], HUB[F[k].to]); return 1; } }
  for (int k = 0; k < nF; k++) { run += F[k].rate / boxes; cdf[k] = run; int i = F[k].from, j = F[k].to; outrate[i] += F[k].rate; inrate[j] += F[k].rate; if (i != SEA) for (int q = 0; q < 48; q++) need30[i][q] += F[k].rate * shapef(F[k].shape, q * .5) / 48;
    double lk = 0; int a = i; while (a != j) { lk += LEG[dl[a][nxt[a][j]] / 2].link; a = nxt[a][j]; } line += F[k].rate / boxes * (dist[i][j] - lk); }
  /* the boxes */
  double top = 0; for (int h = 0; h < 24; h++) top = fmax(top, shape(h));
  int N = (int)(boxes * (days + 2) + .5); double own = boxes - (SEA >= 0 ? outrate[SEA] : 0);
  for (int i = 0; i < N; i++) { double t; do t = rnd() * 24 * (days + 2); while (rnd() * top > shape(t)); double r = rnd(); int lo = 0, hi = nF - 1; while (lo < hi) { int m = (lo + hi) / 2; if (cdf[m] < r) lo = m + 1; else hi = m; }
    Flow *f = &F[lo]; if (f->shape) { double m = f->shape == 1 ? 1 : f->shape == 2 ? top : 24; do t = rnd() * 24 * (days + 2); while (rnd() * m > shapef(f->shape, t)); }
    int id = newtrip(f->from, f->to, 1, t, lo); T[id].sea = f->from == SEA; T[id].plan = t + 5 / 60. + plan_h(f->from, f->to); push(t, READY, id); }
  double left = fleet; for (int h = 0; h < HUBS; h++) if (h != SEA) { idle[h] = (int)(fleet * outrate[h] / own); left -= idle[h]; } idle[spare] += (int)left;
  for (int e = 0; e < E; e++) last[e] = -1;
  if (slot > 0) for (double t = slot / 60; t < 24 * (days + 2) + 12; t += (badslot > 0 && ((blk0 >= 0 && t >= blk0 - 1e-9 && t < blk1 + badafter) || (fmod(t + 1e-9, 24) >= busyfrom && fmod(t + 1e-9, 24) < busyto)) ? badslot : slot) / 60) push(t, SLOT, -1);   /* bigger groups from the minute a track is shut until badafter hours after it opens, and every day from busyfrom to busyto o'clock */
  for (double t = .5; t < 24 * (days + 2); t += .5) push(t, PLAN, 0);
  long done = 0, ontime = 0, late30 = 0, cw15 = 0, bn_all = 0, bn_ok = 0, cn[CLS] = {0}, cok[CLS] = {0}; double hrs = 0, worst = 0; int nst = (int)(24 * (days + 2) * 4) + 400; int *stand = calloc(HUBS * nst, sizeof(int)), *move = calloc(nst, sizeof(int));
  while (hn) { Event ev = pop(); double t = ev.t;
    if (ev.kind == READY) { int h = T[ev.a].from;
      if (h == SEA) { T[ev.a].gotcar = t; seanow++; if (inday(t) && seanow > seamax) seamax = seanow; leave(ev.a, t); }       /* comes in on its own car */
      else if (idle[h] > 0) { idle[h]--; serve(ev.a, t); }
      else { if (qhead[h] + qh[h] == qcap[h]) Q[h] = realloc(Q[h], (qcap[h] = qcap[h] ? 2 * qcap[h] : 256) * sizeof(int)); Q[h][qhead[h] + qh[h]++] = ev.a; if (qh[h] > coming[h]) { int g = nearest(h, 0); if (g >= 0) send_empty(g, h, t); } }
    } else if (ev.kind == FREE) { int h = ev.a; if (qh[h] > 0) { int q = Q[h][qhead[h]++]; qh[h]--; serve(q, t); } else { idle[h]++; int g = nearest(h, 1); if (g >= 0) send_empty(h, g, t); }
    } else if (ev.kind == HOME) { int id = newtrip(ev.a, SEA, 0, t, -1); T[id].sea = 1; T[id].gotcar = t; leave(id, t);          /* back to the sea line at once */
    } else if (ev.kind == PLAN) { /* every half hour: send spare cars ahead of the need of the next 3 hours */
      int q0 = (int)(fmod(t, 24) * 2 + .5) % 48; double have[MH], need[MH];
      for (int h = 0; h < HUBS; h++) { double x = 0; for (int k = 0; k < 6; k++) x += need30[h][(q0 + k) % 48]; need[h] = x + 1.6 * sqrt(x); have[h] = idle[h] + coming[h] + inbound[h] * .8 - qh[h]; }
      for (int h = 0; h < HUBS; h++) if (h != SEA) while (have[h] < need[h] - .999) { int best = -1; for (int g = 0; g < HUBS; g++) if (g != h && idle[g] > 0 && have[g] > need[g] + 1 && (best < 0 || dist[g][h] < dist[best][h])) best = g; if (best < 0) break; send_empty(best, h, t); have[best]--; have[h]++; }
    } else if (ev.kind == SLOT) { /* stagger=1: each stop's groups go at their own minutes, spread over the 10 */
      if (ev.a < 0 && stagger) { for (int h = 0; h < HUBS; h++) { int c = 0; for (int e = 0; e < 2 * LEGS; e++) if ((e & 1 ? LEG[e / 2].b : LEG[e / 2].a) == h) push(t + slot / 60 * fmod(c++ * .382 + h * .618, 1), SLOT, e); } continue; }
      for (int e = ev.a < 0 ? 0 : ev.a; e < (ev.a < 0 ? 2 * LEGS : ev.a + 1); e++) if (wait_n[e]) { int m = 0; int *w = wait_id[e]; qsort(w, wait_n[e], sizeof(int), ratecmp);
        while (m < wait_n[e]) { Str b = {0}; int full = (int)fmin(trainlen, wait_n[e] - m); if (byexit) { int k = 1; while (k < full && exitkey(w[m + k]) == exitkey(w[m])) k++; if (wait_n[e] - m > full) full = k; } b.n = full; memcpy(b.id, w + m, full * sizeof(int)); m += full; to_leg(e, &b, t, t); } wait_n[e] = 0; }
    } else if (ev.kind == ENTER) { Str b = block[ev.a]; enter(b.e, b, t);
    } else { /* a string reaches the junction at the end of leg e */
      Str s = S[ev.a]; int e = s.e, h = e & 1 ? LEG[e / 2].a : LEG[e / 2].b; double L = LEG[e / 2].mi; if (last[e] == ev.a) last[e] = -1;
      int go[CAP], bs[CAP], bn = 0; for (int i = 0; i < s.n; i++) { go[i] = T[s.id[i]].to == h ? -1 : dl[h][nxt[h][T[s.id[i]].to]]; if (!i || go[i] != go[i - 1] || go[i] < 0) bs[bn++] = i; }
      /* cars that stop here are let go one by one, but share one opening of the switch when they are next to each other */
      double tail = bn > 1 ? fmin(splitmi, L) : 0, Lm = L - tail;
      if (inday(t)) { acc(Lm, s.n, s.n); for (int b = 0; b < bn; b++) { int n = (b + 1 < bn ? bs[b + 1] : s.n) - bs[b]; acc(tail, n, n); }
        for (int i = 0; i < s.n; i++) { if (T[s.id[i]].full) { m_full += L; if (LEG[e / 2].first) m_first += L; } else { m_empty += L; if (T[s.id[i]].sea) m_seaback += L; } } }
      if (s.held > 0) heldcars += s.n;
      if (tf) for (int i = 0; i < s.n; i++) { int id = s.id[i], lone = s.n == 1, si = lone ? -1 : ev.a; const char *how = lone ? "alone" : "locked"; double on = s.lead, h_ = s.hill;
        if (linkfirst_(e)) key(id, on - linkh(e), e, -1, how, si);
        key(id, on, e, 0, how, si); if (h_ > 0) { key(id, on + HILL[e].at / CRUISE, e, HILL[e].at, how, si); key(id, on + HILL[e].at / CRUISE + h_, e, HILL[e].at, how, si); }
        if (bn > 1) key(id, on + h_ + Lm / CRUISE, e, Lm, "splitting", ev.a);
        if (LEG[e / 2].at && !linkfirst_(e)) key(id, on + h_ + L / CRUISE, e, L, bn > 1 || lone ? "alone" : "locked", bn > 1 || lone ? -1 : ev.a); }
      int b = 0; double lastst = t; while (b < bn) { int i0 = bs[b], b2 = b + 1; if (go[i0] < 0) while (b2 < bn && go[bs[b2]] < 0) b2++; int i1 = b2 < bn ? bs[b2] : s.n, n = i1 - i0; double svc = (GAP + n * CARFT / 66) / 3600, st;
        if (flat) { st = take(h, e / 2, go[i0] < 0 ? PORT : go[i0] / 2, fifo ? fmax(lastst, inlast[e]) : lastst, svc, t); inlast[e] = st; } else { st = fmax(lastst, in_free[e]); in_free[e] = st + svc; }
        note(h, t, st, svc);
        if (go[i0] < 0) for (int i = i0; i < i1; i++) { int id = s.id[i]; Trip *p = &T[id]; double end = p->full ? st + 2.5 / 60 : st; key(id, t, e, 1e9, p->full ? "unloading" : "alone", -1); if (tf) fprintf(tf, "U %d %.3f %d %d %d\n", id, end * 60, p->from, p->to, p->full);
            if (p->full) { Flow *f = &F[p->flow]; if (inday(end)) slidein[h][hr(end)]++; if (p->sea) push(end, HOME, h); else { inbound[h]--; push(end, FREE, h); }
              if (counted(id)) { double late = end - p->plan; done++; hrs += end - p->ready; cn[f->cls]++; if (late <= 1) { ontime++; cok[f->cls]++; } if (late <= .5) late30++; if (late > worst) worst = late; if (p->gotcar - p->ready <= .25) cw15++;
                if (blk_e >= 0) { int a = p->from, on = 0; while (a != h) { int q = dl[a][nxt[a][h]]; if (q == blk_e || q == blk_e2) on = 1; a = nxt[a][h]; } if (on) { bn_all++; bn_ok += late <= 1; } } }
              for (int q = (int)ceil(end * 4); q <= (int)((end + f->dwd) * 4) && q < nst; q++) stand[h * nst + q]++; if (p->from != SEA) for (int q = (int)ceil(fmax(0, p->ready - f->dwo) * 4); q <= (int)(p->gotcar * 4) && q < nst; q++) stand[p->from * nst + q]++; }
            else if (h == SEA) seanow--; else { coming[h]--; push(st, FREE, h); }
            for (int q = (int)ceil(p->gotcar * 4); q <= (int)(end * 4) && q < nst; q++) move[q]++; }
        else { Str c = {0}; c.n = n; memcpy(c.id, s.id + i0, n * sizeof(int)); double hold = bn > 1 ? stopmin / 60 : 0; if (flat) start(go[i0], &c, st + hold); else to_leg(go[i0], &c, st + hold, t); }
        lastst = st; b = b2; }
    }
  }
  if (tf) { for (int i = 0; i < nT; i++) if (T[i].gotcar > 0) fprintf(tf, "T %d %d %d %d\n", i, T[i].from, T[i].to, T[i].full); fclose(tf); }
  int q0 = (int)(t0 * 4), q1 = (int)(t1 * 4), pm = 0; for (int q = q0; q < q1; q++) if (move[q] > pm) pm = move[q];
  double sp = 0; int hs[MH], hq[MH]; for (int h = 0; h < HUBS; h++) { hs[h] = hq[h] = 0; if (h != SEA) for (int q = q0; q < q1; q++) if (stand[h * nst + q] > hs[h]) { hs[h] = stand[h * nst + q]; hq[h] = q; } sp += hs[h]; }
  printf("{\"boxes\":%.1f,\"slot\":%.0f,\"fleet\":%.0f,\"line_mi\":%.1f,\"locked\":%.4f,\"string\":%.2f,\"drag\":%.4f,\"first\":%.4f,\"empty\":%.4f,\"empty_own\":%.4f,\"hours\":%.3f,\"within_hour\":%.4f,\"within_30\":%.4f,\"car_in_15\":%.4f,\"worst_late_h\":%.2f,\"peak_moving\":%d,\"stands_by_hub\":%.0f,\"sea_cars\":%d,\"held_cars\":%d,\"held_strings\":%d,\"done\":%ld,\"on_track\":%ld,\"on_track_ok\":%ld,",
    boxes, slot, fleet, line, m_lock / m_all, m_str / (m_lock + 1e-9), m_drag / m_all, m_first / m_full, m_empty / m_full, (m_empty - m_seaback) / m_full, hrs / done, (double)ontime / done, (double)late30 / done, (double)cw15 / done, worst, pm, sp, seamax, heldcars, heldstr, done, bn_all, bn_ok);
  printf("\"cls\":["); for (int c = 0; c < CLS; c++) printf("%s[%ld,%ld]", c ? "," : "", cn[c], cok[c]);
  printf("],\"hubs\":["); for (int h = 0; h < HUBS; h++) { int k = 0, jk = 0; for (int q = 1; q < 24; q++) { if (slidein[h][q] + slideout[h][q] > slidein[h][k] + slideout[h][k]) k = q; if (jh[h][q] > jh[h][jk]) jk = q; }
    printf("%s{\"name\":\"%s\",\"out\":%.1f,\"in\":%.1f,\"stands\":%d,\"stands_at\":%.2f,\"slides_h\":%.1f,\"slides_at\":%d,\"groups\":%.1f,\"groups_h\":%.1f,\"wait\":%.3f,\"longest\":%.2f,\"over5\":%.4f,\"slides\":[", h ? "," : "", HUB[h], outrate[h], inrate[h], hs[h], fmod(hq[h] / 4., 24), (slidein[h][k] + slideout[h][k]) / days, k, jcnt[h] / days, jh[h][jk] / days, jcnt[h] ? jsum[h] / jcnt[h] * 60 : 0, jmax[h] * 60, jcnt[h] ? (double)jlate[h] / jcnt[h] : 0); for (int q = 0; q < 24; q++) printf("%s%.2f", q ? "," : "", (slidein[h][q] + slideout[h][q]) / days); printf("]}"); }
  printf("],\"legs\":["); for (int e = 0; e < 2 * LEGS; e++) { int a = e & 1 ? LEG[e / 2].b : LEG[e / 2].a, b = e & 1 ? LEG[e / 2].a : LEG[e / 2].b, k = 0; double tot = 0; for (int q = 0; q < 24; q++) { tot += room[e][q]; if (room[e][q] > room[e][k]) k = q; }
    printf("%s{\"leg\":%d,\"dir\":%d,\"from\":\"%s\",\"to\":\"%s\",\"cars\":%.1f,\"strings\":%.1f,\"room_day\":%.4f,\"room_h\":%.4f,\"at\":%d,\"hill_wait\":%.2f,\"hill_longest\":%.2f,\"room\":[", e ? "," : "", e / 2, e & 1, HUB[a], HUB[b], flow[e] / (days + 2), strs[e] / (days + 2), tot / days / 24, room[e][k] / days, k, HILL[e].n ? HILL[e].sum / HILL[e].n * 60 : 0, HILL[e].max * 60); for (int q = 0; q < 24; q++) printf("%s%.4f", q ? "," : "", room[e][q] / days); printf("]}"); }
  printf("],\"paths\":["); int pc = 0; for (int h = 0; h < HUBS; h++) for (int k = 0; k < nPT[h]; k++) { Path *p = &PT[h][k]; int m = 0; for (int q = 0; q < 24; q++) if (p->use[q] > p->use[m]) m = q;
    printf("%s{\"at\":\"%s\",\"in\":\"%s\",\"out\":\"%s\",\"pi\":%.4f,\"po\":%.4f,\"groups\":%.1f,\"use\":[", pc++ ? "," : "", HUB[h], p->il == PORT ? "port" : HUB[LEG[p->il].a == h ? LEG[p->il].b : LEG[p->il].a], p->ol == PORT ? "port" : HUB[LEG[p->ol].a == h ? LEG[p->ol].b : LEG[p->ol].a], p->pi, p->po, p->cnt / days); for (int q = 0; q < 24; q++) printf("%s%.4f", q ? "," : "", p->use[q] / days); printf("]}"); }
  printf("]}\n"); return 0;
}
