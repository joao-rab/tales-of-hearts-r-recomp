#ifndef HEARTS_CHEATS_H
#define HEARTS_CHEATS_H

#ifdef __cplusplus
extern "C" {
#endif

#define CHEATS_PATH "cheats/PCSE00429.psv"

typedef struct {
    char name[128];
    const char *error;
    int enabled;
} HeartCheat;

const char *hearts_cheats_reload(void);
int hearts_cheats_count(void);
HeartCheat hearts_cheat_info(int index);
void hearts_cheat_enable(int index, int enabled);

#ifdef __cplusplus
}
#endif
#endif
