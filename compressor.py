import sys
import os
import ctypes
import re


c_gsapi_revision_t = ctypes.POINTER(ctypes.c_void_p)
c_gsapi_instance_t = ctypes.c_void_p
STDIO_FUNC = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int)

def get_ghostscript_instance(dll_path):
    try:
        if not os.path.exists(dll_path): return None
        gs = ctypes.CDLL(dll_path)
        gs.gsapi_new_instance.argtypes = [ctypes.POINTER(c_gsapi_instance_t), ctypes.c_void_p]
        gs.gsapi_new_instance.restype = ctypes.c_int
        gs.gsapi_init_with_args.argtypes = [c_gsapi_instance_t, ctypes.c_int, ctypes.POINTER(ctypes.c_char_p)]
        gs.gsapi_init_with_args.restype = ctypes.c_int
        gs.gsapi_exit.argtypes = [c_gsapi_instance_t]
        gs.gsapi_exit.restype = ctypes.c_int
        gs.gsapi_delete_instance.argtypes = [c_gsapi_instance_t]
        gs.gsapi_delete_instance.restype = None
        gs.gsapi_set_stdio.argtypes = [c_gsapi_instance_t, STDIO_FUNC, STDIO_FUNC, STDIO_FUNC]
        gs.gsapi_set_stdio.restype = ctypes.c_int
        return gs
    except Exception as e:
        print(f"DLL Error: {e}")
        return None

def compress_pdf(input_path, output_path, power_level, grayscale=False, progress_callback=None):
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    dll_name = "gsdll64.dll" if sys.platform.startswith("win") else "libgs.so"
    dll_path = os.path.join(base_path, dll_name)
    gs_lib = get_ghostscript_instance(dll_path)
    if not gs_lib: return False
    settings_map = {
        "low": "/printer",
        "balanced": "/ebook",
        "high": "/screen",
        "extreme": "/default"
    }
    quality = settings_map.get(power_level, "/ebook")
    args = [
        b"ps2pdf", b"-dNOPAUSE", b"-dBATCH", b"-dSAFER",
        b"-sDEVICE=pdfwrite", b"-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS={quality}".encode('utf-8'),
        f"-sOutputFile={output_path}".encode('utf-8')
    ]
    if grayscale:
        args.append(b"-sColorConversionStrategy=Gray")
        args.append(b"-dProcessColorModel=/DeviceGray")
    args.append(b"-f")
    args.append(input_path.encode('utf-8'))
    state = {'total_pages': 0}
    def my_stdout(handle, char_ptr, length):
        try:
            text = ctypes.string_at(char_ptr, length).decode('utf-8', errors='ignore')
            if "Processing pages" in text:
                match = re.search(r"through (\d+)", text)
                if match:
                    state['total_pages'] = int(match.group(1))
                    if progress_callback: progress_callback("START", state['total_pages'])
            if "Page" in text:
                match = re.search(r"Page (\d+)", text)
                if match:
                    page_num = int(match.group(1))
                    if progress_callback: progress_callback("UPDATE", page_num)
        except: pass
        return length
    c_stdout = STDIO_FUNC(my_stdout)
    c_stdin = STDIO_FUNC(lambda h, c, l: 0)
    c_stderr = STDIO_FUNC(lambda h, c, l: length)
    argc = len(args)
    argv = (ctypes.c_char_p * argc)(*args)
    instance = c_gsapi_instance_t()
    try:
        if gs_lib.gsapi_new_instance(ctypes.byref(instance), None) != 0: return False
        gs_lib.gsapi_set_stdio(instance, c_stdin, c_stdout, c_stderr)
        code = gs_lib.gsapi_init_with_args(instance, argc, argv)
        gs_lib.gsapi_exit(instance)
        gs_lib.gsapi_delete_instance(instance)
        return True if (code == 0 or code == -101) else False
    except Exception as e:
        print(f"Error: {e}")
        return False