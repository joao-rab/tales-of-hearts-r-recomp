/* Send the Vita's trophy events through the official Recomp Achievements SDK. */
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "hearts_achievements.h"
#include "hearts_version.h"
#include "rl_achievements.h"

enum { TROPHY_COUNT = 40 };
/* Serialize the SDK's game-thread calls and frame pump. The active flag is read on every frame. */
static pthread_mutex_t ach_lock = PTHREAD_MUTEX_INITIALIZER;
static int active;
static unsigned char reported[TROPHY_COUNT];
static int cheats_reported;

void hearts_ach_init(void) {
    const char *session = getenv("RL_SESSION"), *test = getenv("RL_ACH_TEST");
    if ((!session || !*session) && (!test || !*test)) return;
    rl_ach_set_info("tales-of-hearts-r-recomp", HEARTS_VERSION);
    rl_ach_init("", NULL, NULL);
    __atomic_store_n(&active, 1, __ATOMIC_RELEASE);
}

static int enter(void) {
    if (!__atomic_load_n(&active, __ATOMIC_ACQUIRE)) return 0;
    pthread_mutex_lock(&ach_lock);
    if (__atomic_load_n(&active, __ATOMIC_RELAXED)) return 1;
    pthread_mutex_unlock(&ach_lock);
    return 0;
}

void hearts_ach_frame(void) {
    if (!enter()) return;
    rl_ach_frame();
    pthread_mutex_unlock(&ach_lock);
}

void hearts_ach_shutdown(void) {
    if (!enter()) return;
    __atomic_store_n(&active, 0, __ATOMIC_RELEASE);
    rl_ach_shutdown();
    pthread_mutex_unlock(&ach_lock);
}

int hearts_ach_trophy(const char *set, unsigned id, int earlier) {
    if (id >= TROPHY_COUNT || strcmp(set, HEARTS_TROPHY_SET) || !enter()) return 0;
    char event[24];
    snprintf(event, sizeof event, "vita_trophy_%03u", id);
    if (!earlier) rl_ach_event(event);
    else if (!reported[id]) rl_ach_event_earlier(event);
    reported[id] = 1;
    int quiet = !earlier && rl_ach_connected() && rl_ach_quiet_toasts();
    pthread_mutex_unlock(&ach_lock);
    return quiet;
}

void hearts_ach_save_open(const char *path) {
    const char prefix[] = "savedata0:";
    const char payload[] = "TOH_DATA";
    if (strncmp(path, prefix, sizeof prefix - 1)) return;
    path += sizeof prefix - 1;
    path += strspn(path, "/\\");
    if (strncmp(path, payload, sizeof payload - 1)) return;
    path += sizeof payload - 1;
    if (strspn(path, "0123456789") != 4 || strcmp(path + 4, ".bin") || !enter()) return;
    rl_ach_save_loaded();
    pthread_mutex_unlock(&ach_lock);
}

void hearts_ach_cheats_enabled(void) {
    if (!enter()) return;
    if (!cheats_reported) {
        rl_ach_casual("cheats");
        cheats_reported = 1;
    }
    pthread_mutex_unlock(&ach_lock);
}
