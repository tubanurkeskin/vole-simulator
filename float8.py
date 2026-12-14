class FloatOverflowError(Exception):
    """Raised when floating-point exponent exceeds maximum representable value (+3)."""
    pass


def decode_float8(byte_val: int) -> float:
    byte_val &= 0xFF
    if byte_val == 0x00 or byte_val == 0x80:
        return 0.0

    sign = -1.0 if (byte_val & 0x80) else 1.0
    exp_bits = (byte_val >> 4) & 0x07
    mantissa_bits = byte_val & 0x0F

    exponent = exp_bits - 4
    mantissa = mantissa_bits / 16.0

    return sign * mantissa * (2.0 ** exponent)


def encode_float8(value: float) -> int:
    if value == 0.0:
        return 0x00

    sign_bit = 1 if value < 0 else 0
    abs_val = abs(value)

    exponent = 0
    if abs_val >= 1.0:
        while abs_val >= 1.0:
            abs_val /= 2.0
            exponent += 1
    else:
        while abs_val < 0.5 and exponent > -10:
            abs_val *= 2.0
            exponent -= 1

    if exponent > 3:
        raise FloatOverflowError(f"Floating-point overflow: exponent {exponent} > 3")

    if exponent < -4:
        return 0x00

    mantissa_int = int(abs_val * 16.0) & 0x0F
    if mantissa_int == 0:
        return 0x00

    exp_bits = (exponent + 4) & 0x07
    return (sign_bit << 7) | (exp_bits << 4) | mantissa_int


def add_float8(byte1: int, byte2: int) -> int:
    byte1 &= 0xFF
    byte2 &= 0xFF

    if (byte1 & 0x7F) == 0:
        if (byte2 & 0x7F) == 0:
            return 0x00
        return encode_float8(decode_float8(byte2))
    if (byte2 & 0x7F) == 0:
        return encode_float8(decode_float8(byte1))

    s1 = -1 if (byte1 & 0x80) else 1
    e1 = ((byte1 >> 4) & 0x07) - 4
    m1 = byte1 & 0x0F

    s2 = -1 if (byte2 & 0x80) else 1
    e2 = ((byte2 >> 4) & 0x07) - 4
    m2 = byte2 & 0x0F

    m1_ext = m1 << 8
    m2_ext = m2 << 8

    if e1 > e2:
        shift = e1 - e2
        m2_ext >>= shift
        target_exp = e1
    elif e2 > e1:
        shift = e2 - e1
        m1_ext >>= shift
        target_exp = e2
    else:
        target_exp = e1

    signed_sum = (s1 * m1_ext) + (s2 * m2_ext)

    if signed_sum == 0:
        return 0x00

    res_sign = 1 if signed_sum < 0 else 0
    mag = abs(signed_sum)

    while mag >= 4096:
        mag >>= 1
        target_exp += 1

    while mag < 2048 and target_exp > -10:
        mag <<= 1
        target_exp -= 1

    if target_exp > 3:
        raise FloatOverflowError(f"FLOAT OVERFLOW during addition (exponent {target_exp} > 3)")

    if target_exp < -4:
        return 0x00

    final_mantissa = (mag >> 8) & 0x0F
    if final_mantissa == 0:
        return 0x00

    exp_bits = (target_exp + 4) & 0x07
    return (res_sign << 7) | (exp_bits << 4) | final_mantissa

