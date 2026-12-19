#ifndef HEARTS_ACHIEVEMENTS_H
#define HEARTS_ACHIEVEMENTS_H

#ifdef __cplusplus
extern "C" {
#endif

#define HEARTS_TROPHY_SET "NPWR06702_00"

void hearts_ach_init(void);
void hearts_ach_frame(void);
void hearts_ach_shutdown(void);
void hearts_ach_save_open(const char *path);
void hearts_ach_cheats_enabled(void);
/* Returns 1 when the launcher has taken over live notifications. */
int hearts_ach_trophy(const char *set, unsigned id, int earlier);

#ifdef __cplusplus
}
#endif
#endif
