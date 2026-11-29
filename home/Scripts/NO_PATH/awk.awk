#!/usr/bin/awk -f
function s16(x) {
    x = int(x) % 65536
    if (x < 0) x += 65536
        return (x >= 32768) ? x - 65536 : x
}
function s32(x) {
    x = int(x) % 4294967296
    if (x < 0) x += 4294967296
        return (x >= 2147483648) ? x - 4294967296 : x
}

function sat32(x) {
    if (x >  2147483647) return  2147483647
        if (x < -2147483648) return -2147483648
            return x
}

function dpwssds(acc, a0, a1, b0, b1) {
    return sat32(s32(acc) + s16(a0) * s16(b0) + s16(a1) * s16(b1))
}

{ printf "%d\n", dpwssds($1, $2, $3, $4, $5) }
