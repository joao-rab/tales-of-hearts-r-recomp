#include <assert.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static uint8_t data[32];
static void WR8(uint32_t address, uint8_t value) {
    data[address - 0x811cb000u] = value;
}
static void WR16(uint32_t address, uint16_t value) {
    WR8(address, (uint8_t)value);
    WR8(address + 1, (uint8_t)(value >> 8));
}
static void WR32(uint32_t address, uint32_t value) {
    WR16(address, (uint16_t)value);
    WR16(address + 2, (uint16_t)(value >> 16));
}

#include "../kit/overrides/runtime/gfx/cheats.inc"

static void test_runtime(void) {
    FILE *file = tmpfile();
    assert(file);
    fputs("\xef\xbb\xbf# PCSE00429\r\n"
          "_V1 Direct write\r\n"
          "$0000 811CB000 000000AB # comment\r\n"
          "$0100 811CB002 0000CDEF\r\n"
          "$0200 811CB004 12345678\r\n"
          "_V0 Mixed\r\n"
          "$0000 811CB009 000000FF\r\n"
          "$4001 811CB00A 000000FF\r\n"
          "_V0 Crosses end of data\r\n"
          "$0200 8134056A 12345678\r\n"
          "_V0 Code segment\r\n"
          "$0200 81000000 12345678\r\n"
          "_V0 Bad line\r\n"
          "$0200 811CB008 000X0000\r\n", file);
    rewind(file);
    assert(!cheat_read_file(file));
    fclose(file);
    assert(hearts_cheats_count() == 5);
    assert(!strcmp(hearts_cheat_info(0).name, "Direct write"));
    hearts_cheats_frame();
    assert(data[0] == 0 && !hearts_cheat_info(0).enabled);
    for (int i = 1; i < 5; i++) {
        assert(hearts_cheat_info(i).error);
        hearts_cheat_enable(i, 1);
        assert(!hearts_cheat_info(i).enabled);
    }
    hearts_cheat_enable(0, 1);
    hearts_cheats_frame();
    const uint8_t expected[] = {0xab, 0, 0xef, 0xcd, 0x78, 0x56, 0x34, 0x12, 0, 0};
    assert(!memcmp(data, expected, sizeof expected));
    hearts_cheat_enable(0, 0);
    hearts_cheats_frame();
    assert(!memcmp(data, expected, sizeof expected));
    data[0] = 0;
    hearts_cheats_frame();
    assert(data[0] == 0);
}

static void test_series(void) {
    cheat_count = 0;
    memset(data, 0, sizeof data);
    FILE *file = tmpfile();
    assert(file);
    fputs("_V0 Series\n"
          "$4001 811CB000 000000FF\n"
          "$0003 00000002 00000001\n"
          "$4101 811CB008 0000FFFE\n"
          "# Comment before the series parameters\n"
          "$0002 00000004 00000003\n"
          "$4201 811CB010 FFFF0000\n"
          "$0002 00000008 00010001\n"
          "_V0 Missing parameters\n"
          "$4001 811CB002 000000FF\n"
          "_V0 Group with a bad series\n"
          "$0000 811CB002 000000FF\n"
          "$4201 81340564 00000001\n"
          "$0002 00000005 00000000\n"
          "_V0 Overflowing address\n"
          "$4001 811CB002 000000FF\n"
          "$0002 FFFFFFFF 00000000\n"
          "_V0 Invalid count\n"
          "$4001 811CB002 000000FF\n"
          "$0000 00000000 00000000\n"
          "_V0 Oversized series\n"
          "$4001 811CB002 000000FF\n"
          "$1001 00000000 00000000\n", file);
    rewind(file);
    assert(!cheat_read_file(file));
    fclose(file);
    assert(hearts_cheats_count() == 6);
    assert(!hearts_cheat_info(0).error);
    hearts_cheat_enable(0, 1);
    for (int i = 1; i < 6; i++) {
        assert(hearts_cheat_info(i).error);
        hearts_cheat_enable(i, 1);
        assert(!hearts_cheat_info(i).enabled);
    }
    hearts_cheats_frame();
    const uint8_t expected[32] = {
        0xff, 0, 0, 0, 1, 0, 0, 0, 0xfe, 0xff, 0, 0, 1, 0, 0, 0,
        0, 0, 0xff, 0xff, 0, 0, 0, 0, 1, 0, 0, 0,
    };
    assert(!memcmp(data, expected, sizeof expected));
    hearts_cheat_enable(0, 0);
    data[4] = 0;
    hearts_cheats_frame();
    assert(data[4] == 0);
}

int main(int argc, char **argv) {
    (void)argv;
    test_runtime();
    test_series();
    if (argc > 1) {
        assert(!hearts_cheats_reload());
        assert(hearts_cheats_count() > 5);
        assert(!strcmp(hearts_cheat_info(0).name, "Max Gald"));
        assert(!hearts_cheat_info(0).error && !hearts_cheat_info(0).enabled);
        assert(!strcmp(hearts_cheat_info(1).name, "Max Grade"));
        assert(!hearts_cheat_info(1).error && !hearts_cheat_info(1).enabled);
        int compatible = 0, series = 0;
        for (int i = 0; i < hearts_cheats_count(); i++) {
            HeartCheat info = hearts_cheat_info(i);
            assert(!info.enabled);
            if (info.error) continue;
            compatible++;
            CheatGroup *group = &cheat_groups[i];
            for (unsigned j = 0; j < group->count; j++) {
                if (group->writes[j].repeats <= 1) continue;
                series++;
                break;
            }
        }
        assert(compatible == 21 && series == 16);
        printf("%d compatible cheats, including %d with repeated writes.\n", compatible, series);
    }
    return 0;
}
