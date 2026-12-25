/* COPY of sim/swarm.c with the catch-up rule fixed. Made by the traffic engineer, December 24, 2026.
 * Use:  node swarm_fixed.js DAYS MODE
 *   MODE 0 = the rule as in sim/swarm.c (must print the same table as sim/swarm_result.txt)
 *   MODE 1 = one-line fix: the gap is measured from when the string's first car left, not the last joiner
 *   MODE 2 = fix, plus honest sums: the string grows along the leg, and catching at 50 mph costs more air drag
 *
 * Ohio Swarm Line: event-driven traffic simulation of cars that catch up, lock into strings and split.
 *
 * Build and run:  gcc -O3 -march=native sim/swarm.c -o sim/swarm -lm && ./sim/swarm 400
 *                 (400 = days simulated at each traffic level; 14 million trips, about 20 seconds)
 *
 * What it does
 *   Boxes appear at random times all day at 20 hubs and follow the shortest path over 21 legs.
 *   A car runs at 45 mph. If a string left the same hub on the same leg shortly before, it speeds up to 50 mph,
 *   catches it, locks on, and stays locked to the end of the leg. Strings hold up to 10 cars.
 *   Every hub splits all strings, and cars re-form for the next leg.
 *
 * What it leaves out (the traffic engineer's job)
 *   Demand is spread by city size and distance, not by real shippers. No morning or weekday peaks.
 *   No waiting at switches, slide ports, chargers or for blocked track. No breakdowns, no empty cars returning.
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
/* pull of each hub, roughly metro population in millions */
static const double PULL[HUBS] = {2.1, .31, .14, 1.1, 1.1, .15, 2.1, .20, .81, .14, .18, .12, .10, .62, .14, .45, .18, .05, .09, .25};
static const struct { int a, b; double mi; } LEG[LEGS] = {
    {0, 1, 24}, {1, 14, 32}, {14, 13, 55},                                       /* Turnpike */
    {0, 2, 72}, {2, 3, 55}, {3, 4, 16}, {4, 5, 38}, {5, 6, 62},                  /* I-71 spine, 243 miles */
    {6, 7, 33}, {7, 8, 24}, {8, 10, 38}, {10, 11, 34}, {11, 12, 33}, {12, 13, 45}, /* I-75 */
    {4, 9, 44}, {9, 8, 26},                                                      /* I-70 tie */
    {0, 15, 55},                                                                 /* Lordstown */
    {4, 16, 33}, {16, 17, 36}, {17, 18, 33}, {18, 19, 45}};                      /* state-owned line, today's track */

static double dist[HUBS][HUBS];
static int next_hub[HUBS][HUBS], dir_leg[HUBS][HUBS]; /* dir_leg: leg number * 2, +1 if run backward */

/* small fast random numbers, 0 to 1 */
static unsigned long long rs[2] = {88172645463325252ULL, 1234567ULL};
static double rnd(void) {
    unsigned long long x = rs[0], y = rs[1];
    rs[0] = y; x ^= x << 23; rs[1] = x ^ y ^ (x >> 17) ^ (y >> 26);
    return ((rs[1] + y) >> 11) * (1.0 / 9007199254740992.0);
}

/* events: "box b is ready to leave its current hub at time t" (hours), earliest first */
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

/* one open string per leg and direction */
static double lead_t[2 * LEGS], tail_t[2 * LEGS], locked_mi[2 * LEGS][CAP];
static int cars[2 * LEGS];
static double sum_locked, sum_string, sum_drag;
static int MODE = 1;

/* air drag of k locked cars, as a share of k cars alone: the nose takes .8, the tail .5, each car between .3 */
static double drag_share(int k) { return k == 1 ? 1 : k == 2 ? .65 : (.8 + .5 + (k - 2) * .3) / k; }

static void close_string(int e) {
    int k = cars[e];
    double L = LEG[e / 2].mi;
    if (MODE == 2) { /* car q locks at mile c[q] = L - locked_mi; from c[j-1] to c[j] the string has j cars (j counted from 1) */
        double fast = (CATCH / CRUISE) * (CATCH / CRUISE); /* air drag grows with the square of speed */
        if (k == 1) { sum_drag += L; return; }
        if (k == 0) return;
        sum_drag += (L - locked_mi[e][1]);                       /* the first car, alone at 45 mph until car 2 arrives */
        for (int q = 1; q < k; q++) sum_drag += (L - locked_mi[e][q]) * fast; /* each chaser, alone at 50 mph */
        for (int j = 2; j <= k; j++) {
            double from = L - locked_mi[e][j - 1], to = j < k ? L - locked_mi[e][j] : L, seg = to - from;
            sum_locked += j * seg; sum_string += j * j * seg; sum_drag += j * seg * drag_share(j);
        }
        return;
    }
    for (int q = 0; q < k; q++) {
        double m = q ? locked_mi[e][q] : (k > 1 ? locked_mi[e][1] : 0); /* the leader is locked once car 2 arrives */
        sum_locked += m; sum_string += m * k; sum_drag += m * drag_share(k) + (L - m);
    }
}

int main(int argc, char **argv) {
    int days = argc > 1 ? atoi(argv[1]) : 100;
    if (argc > 2) MODE = atoi(argv[2]);
    double route = 0;
    for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) { dist[i][j] = i == j ? 0 : 1e9; next_hub[i][j] = j; }
    for (int e = 0; e < LEGS; e++) {
        int a = LEG[e].a, b = LEG[e].b;
        dist[a][b] = dist[b][a] = LEG[e].mi; dir_leg[a][b] = 2 * e; dir_leg[b][a] = 2 * e + 1; route += LEG[e].mi;
    }
    for (int k = 0; k < HUBS; k++) for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++)
        if (dist[i][k] + dist[k][j] < dist[i][j] - 1e-9) { dist[i][j] = dist[i][k] + dist[k][j]; next_hub[i][j] = next_hub[i][k]; }

    /* who ships to whom: gravity model, trips of 40 miles or more */
    double cdf[HUBS * HUBS], total = 0;
    for (int i = 0; i < HUBS; i++) for (int j = 0; j < HUBS; j++) {
        if (i != j && dist[i][j] >= 40) total += PULL[i] * PULL[j] / pow(dist[i][j], .7);
        cdf[i * HUBS + j] = total;
    }
    printf("%.0f route miles, %d days at each level\n", route, days);
    printf("boxes_per_day  avg_trip_mi  avg_hours  locked_miles_pct  cars_per_string  air_drag_pct_of_solo  busiest_leg_one_way\n");

    const int LEVEL[] = {300, 1000, 3000, 6000, 10000, 15000};
    for (int v = 0; v < 6; v++) {
        int n = LEVEL[v] * days;
        int *at = malloc(n * sizeof *at), *to = malloc(n * sizeof *to);
        double *born = malloc(n * sizeof *born), miles = 0, hours = 0, flow[2 * LEGS] = {0};
        heap = malloc((n + 4) * sizeof *heap); heap_n = 0;
        sum_locked = sum_string = sum_drag = 0;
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
            double L = LEG[e / 2].mi, wait_min = (ev.t - (MODE ? lead_t[e] : tail_t[e])) * 60, out; /* THE FIX: lead_t, not tail_t */
            double catch_mi = wait_min / 60 * CRUISE * CATCH / (CATCH - CRUISE); /* miles needed to close the gap */
            flow[e]++;
            if (cars[e] && cars[e] < CAP && catch_mi < L) {
                locked_mi[e][cars[e]++] = L - catch_mi; tail_t[e] = ev.t;
                out = fmax(lead_t[e] + L / CRUISE, ev.t + L / CATCH);
            } else {
                close_string(e);
                lead_t[e] = tail_t[e] = ev.t; cars[e] = 1; locked_mi[e][0] = L; out = ev.t + L / CRUISE;
            }
            at[b] = hub;
            push(out, b);
        }
        int top = 0;
        for (int e = 0; e < 2 * LEGS; e++) { close_string(e); cars[e] = 0; if (flow[e] > flow[top]) top = e; }
        printf("%13d  %11.0f  %9.2f  %16.0f  %15.1f  %20.0f  %s to %s, %.0f\n", LEVEL[v], miles / n, hours / n, 100 * sum_locked / miles,
               sum_string / (sum_locked + 1e-9), 100 * sum_drag / miles, HUB[LEG[top / 2].a], HUB[LEG[top / 2].b], flow[top] / days);
        if (LEVEL[v] == 6000) {
            FILE *f = fopen(MODE ? "bug/legs_6000_fixed.csv" : "bug/legs_6000_orig.csv", "w");
            if (f) {
                fprintf(f, "from,to,miles,boxes_per_day_both_ways\n");
                for (int e = 0; e < LEGS; e++) fprintf(f, "%s,%s,%.0f,%.0f\n", HUB[LEG[e].a], HUB[LEG[e].b], LEG[e].mi, (flow[2 * e] + flow[2 * e + 1]) / days);
                fclose(f);
            }
        }
        free(at); free(to); free(born); free(heap);
    }
    return 0;
}
