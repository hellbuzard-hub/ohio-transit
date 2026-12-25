/* Audit copy of sim/swarm.c. Same hubs, same demand, same random numbers. Changes are marked AUDIT. It writes no files.
 *
 * Build:  bash work/lead/cc.sh work/auditor/swarm_audit.c <scratch>/swarm_audit.js
 * Run:    node <scratch>/swarm_audit.js 100 <mode>
 *   mode 0  as shipped, and it also counts "ghosts": cars counted as locked that reach the hub after their own string
 *   mode 1  one-word fix only: catch-up measured from the string's front car (lead_t), not from the last car to leave (tail_t)
 *   mode 2  the full fix: mode 1, plus three counting repairs in close_string()
 *             a. each mile uses the number of cars locked at that mile, not the final number
 *             b. cars that leave a hub together stay locked to each other while they chase
 *             c. miles run at 50 mph are charged for 50 mph drag
 * An optional third number is seconds between cars when a string reaches a hub (0 as shipped, which re-forms strings on the spot).
 * With 15, every string splits into single cars at every hub, the worst case for the 15 second switch gap in spec/numbers.json.
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { HUBS = 20, LEGS = 21, CAP = 10 };
static const double CRUISE = 45, CATCH = 50; /* mph */

static const char *HUB[HUBS] = {
    "Cleveland", "Elyria-Lorain", "Mansfield", "Columbus North", "Columbus South", "Jeffersonville", "Cincinnati",
    "Middletown", "Dayton", "Springfield", "Sidney-Anna", "Lima", "Findlay", "Toledo", "Sandusky-Norwalk",
    "Lordstown", "Newark", "Coshocton", "Dennison", "Mingo Junction"};
static const double PULL[HUBS] = {2.1, .31, .14, 1.1, 1.1, .15, 2.1, .20, .81, .14, .18, .12, .10, .62, .14, .45, .18, .05, .09, .25};
static const struct { int a, b; double mi; } LEG[LEGS] = {
    {0, 1, 24}, {1, 14, 32}, {14, 13, 55},
    {0, 2, 72}, {2, 3, 55}, {3, 4, 16}, {4, 5, 38}, {5, 6, 62},
    {6, 7, 33}, {7, 8, 24}, {8, 10, 38}, {10, 11, 34}, {11, 12, 33}, {12, 13, 45},
    {4, 9, 44}, {9, 8, 26},
    {0, 15, 55},
    {4, 16, 33}, {16, 17, 36}, {17, 18, 33}, {18, 19, 45}};

static double dist[HUBS][HUBS];
static int next_hub[HUBS][HUBS], dir_leg[HUBS][HUBS];

static unsigned long long rs[2] = {88172645463325252ULL, 1234567ULL};
static double rnd(void) {
    unsigned long long x = rs[0], y = rs[1];
    rs[0] = y; x ^= x << 23; rs[1] = x ^ y ^ (x >> 17) ^ (y >> 26);
    return ((rs[1] + y) >> 11) * (1.0 / 9007199254740992.0);
}

typedef struct { double t; int box; } Event;
static Event *heap; static int heap_n;
static void push(double t, int box) {
    int i = heap_n++;
    while (i && heap[(i - 1) / 2].t > t) { heap[i] = heap[(i - 1) / 2]; i = (i - 1) / 2; }
    heap[i].t = t; heap[i].box = box;
}
static Event pop(void) {
    Event top = heap[0], last = heap[--heap_n];
    int i = 0;
    for (;;) {
        int c = 2 * i + 1;
        if (c >= heap_n) break;
        if (c + 1 < heap_n && heap[c + 1].t < heap[c].t) c++;
        if (heap[c].t >= last.t) break;
        heap[i] = heap[c]; i = c;
    }
    heap[i] = last;
    return top;
}

static int mode; static double gap_h; /* AUDIT */
static double lead_t[2 * LEGS], tail_t[2 * LEGS], locked_mi[2 * LEGS][CAP], meet_mi[2 * LEGS][CAP]; /* AUDIT: meet_mi, where each car reaches the string */
static int cars[2 * LEGS];
static double sum_locked, sum_string, sum_drag, ghost_mi, joined, ghosts; /* AUDIT: last three */

static double drag_share(int k) { return k == 1 ? 1 : k == 2 ? .65 : (.8 + .5 + (k - 2) * .3) / k; }

static void close_string(int e) {
    int k = cars[e];
    double L = LEG[e / 2].mi;
    if (mode < 2) {
        for (int q = 0; q < k; q++) {
            double m = q ? locked_mi[e][q] : (k > 1 ? locked_mi[e][1] : 0);
            sum_locked += m; sum_string += m * k; sum_drag += m * drag_share(k) + (L - m);
        }
        return;
    }
    /* AUDIT: the full fix. meet_mi rises along the string, and cars that left together share one value. */
    const double FAST = CATCH * CATCH / (CRUISE * CRUISE); /* drag at 50 mph over drag at 45 */
    for (int q = 0; q < k;) {
        int g = 1;
        while (q + g < k && meet_mi[e][q + g] == meet_mi[e][q]) g++; /* g cars left the hub together */
        double from = meet_mi[e][q], to = q + g < k ? meet_mi[e][q + g] : L;
        int j = q + g; /* cars in the string between this meeting and the next */
        if (from > 0) { /* this group chased at 50 mph until mile "from" */
            if (g > 1) { sum_locked += g * from; sum_string += (double)g * g * from; }
            sum_drag += g * from * drag_share(g) * FAST;
        }
        if (j > 1) { sum_locked += j * (to - from); sum_string += (double)j * j * (to - from); }
        sum_drag += j * (to - from) * drag_share(j);
        q += g;
    }
}

int main(int argc, char **argv) {
    int days = argc > 1 ? atoi(argv[1]) : 100;
    mode = argc > 2 ? atoi(argv[2]) : 0;
    for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) { dist[i][j] = i == j ? 0 : 1e9; next_hub[i][j] = j; }
    for (int e = 0; e < LEGS; e++) {
        int a = LEG[e].a, b = LEG[e].b;
        dist[a][b] = dist[b][a] = LEG[e].mi; dir_leg[a][b] = 2 * e; dir_leg[b][a] = 2 * e + 1;
    }
    for (int k = 0; k < HUBS; k++) for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++)
        if (dist[i][k] + dist[k][j] < dist[i][j] - 1e-9) { dist[i][j] = dist[i][k] + dist[k][j]; next_hub[i][j] = next_hub[i][k]; }
    double cdf[HUBS * HUBS], total = 0;
    for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) {
        if (i != j && dist[i][j] >= 40) total += PULL[i] * PULL[j] / pow(dist[i][j], .7);
        cdf[i * HUBS + j] = total;
    }
    gap_h = (argc > 3 ? atof(argv[3]) : 0) / 3600;
    printf("mode %d, %d days at each level, %.0f s between cars at a hub\n", mode, days, gap_h * 3600);
    printf("boxes_per_day  avg_trip_mi  avg_hours  locked_pct  cars_per_string  drag_pct  ghosts_pct_of_joins  ghost_pct_of_locked_miles\n");
    const int LEVEL[] = {300, 1000, 3000, 6000, 10000, 15000};
    for (int v = 0; v < 6; v++) {
        int n = LEVEL[v] * days;
        int *at = malloc(n * sizeof *at), *to = malloc(n * sizeof *to);
        double *born = malloc(n * sizeof *born), miles = 0, hours = 0;
        heap = malloc((n + 4) * sizeof *heap); heap_n = 0;
        sum_locked = sum_string = sum_drag = ghost_mi = joined = ghosts = 0;
        for (int e = 0; e < 2 * LEGS; e++) { lead_t[e] = tail_t[e] = -1e9; cars[e] = 0; }
        for (int i = 0; i < n; i++) {
            double r = rnd() * total; int k = 0;
            while (cdf[k] < r) k++;
            at[i] = k / HUBS; to[i] = k % HUBS; born[i] = rnd() * days * 24;
            miles += dist[at[i]][to[i]];
            push(born[i], i);
        }
        while (heap_n) {
            Event ev = pop(); int b = ev.box;
            if (at[b] == to[b]) { hours += ev.t - born[b]; continue; }
            int hub = next_hub[at[b]][to[b]], e = dir_leg[at[b]][hub];
            double L = LEG[e / 2].mi, out;
            double since = ev.t - (mode ? lead_t[e] : tail_t[e]); /* AUDIT: the fix */
            double catch_mi = since * CRUISE * CATCH / (CATCH - CRUISE);
            if (cars[e] && cars[e] < CAP && catch_mi < L) {
                double alone = ev.t + L / CATCH, string = lead_t[e] + L / CRUISE;
                joined++;
                if (alone > string + 1e-9) { ghosts++; ghost_mi += L - catch_mi; } /* AUDIT: "locked", yet it arrives after its string */
                meet_mi[e][cars[e]] = catch_mi; locked_mi[e][cars[e]++] = L - catch_mi; tail_t[e] = ev.t;
                out = fmax(string, alone) + (cars[e] - 1) * gap_h;
            } else {
                close_string(e);
                lead_t[e] = tail_t[e] = ev.t; cars[e] = 1; locked_mi[e][0] = L; meet_mi[e][0] = 0; out = ev.t + L / CRUISE;
            }
            at[b] = hub;
            push(out, b);
        }
        for (int e = 0; e < 2 * LEGS; e++) { close_string(e); cars[e] = 0; }
        printf("%13d  %11.1f  %9.2f  %10.1f  %15.1f  %8.1f  %19.1f  %25.1f\n", LEVEL[v], miles / n, hours / n, 100 * sum_locked / miles,
               sum_string / (sum_locked + 1e-9), 100 * sum_drag / miles, 100 * ghosts / (joined + 1e-9), 100 * ghost_mi / (sum_locked + 1e-9));
        free(at); free(to); free(born); free(heap);
    }
    return 0;
}
