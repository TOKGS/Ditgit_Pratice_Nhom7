import os

def tflite_to_c_array(tflite_path, c_file_path, var_name):
    with open(tflite_path, "rb") as f:
        tflite_data = f.read()

    with open(c_file_path, "w") as f:
        f.write(f"#ifndef {var_name.upper()}_H_\n")
        f.write(f"#define {var_name.upper()}_H_\n\n")
        
        # Depending on platform, you might need alignas(8)
        # f.write("#ifdef __has_attribute\n#define HAVE_ATTRIBUTE(x) __has_attribute(x)\n#else\n#define HAVE_ATTRIBUTE(x) 0\n#endif\n")
        # f.write("#if HAVE_ATTRIBUTE(aligned) || (defined(__GNUC__) && !defined(__clang__))\n")
        # f.write("#define DATA_ALIGN_ATTRIBUTE __attribute__((aligned(8)))\n")
        # f.write("#else\n#define DATA_ALIGN_ATTRIBUTE\n#endif\n\n")

        f.write(f"extern const unsigned char {var_name}[];\n")
        f.write(f"extern const int {var_name}_len;\n\n")
        
        f.write(f"const unsigned char {var_name}[] = {{\n")
        
        hex_array = [f"0x{val:02x}" for val in tflite_data]
        for i in range(0, len(hex_array), 12):
            f.write("  " + ", ".join(hex_array[i:i+12]) + ",\n")
            
        f.write("};\n")
        f.write(f"const int {var_name}_len = {len(tflite_data)};\n\n")
        f.write(f"#endif // {var_name.upper()}_H_\n")

if __name__ == "__main__":
    tflite_to_c_array(
        "e:/DIGIT_practice/python_code/digit_model_NCKH_float32.tflite",
        "e:/DIGIT_practice/ESP32_INO/model_digit_NCKH/digit_model_NCKH.h",
        "model_data"
    )
