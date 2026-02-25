"""
main.py
-------
Entry point của hệ thống phát hiện cà chua chín/xanh.

Workflow:
    1. Phát hiện camera khả dụng.
    2. Khởi tạo camera và cửa sổ Controls.
    3. Vòng lặp chính: đọc frame → xử lý → hiển thị → phím tắt.
    4. Dọn dẹp và thoát.

Phím tắt:
    q  – Thoát
    c  – Chuyển camera tiếp theo
    s  – Lưu ảnh kết quả
    r  – Reset trackbar về mặc định
    d  – Bật/tắt cửa sổ debug
    f  – In thống kê lọc ra console
"""

import time
import cv2

from .config import circle_history, fps_history
from .detector import process_frame
from .display import create_control_window, create_display_grid, get_trackbar_values, reset_trackbars
from .utils import calculate_smooth_fps

# Tên cửa sổ chính
_WIN_MAIN  = "Tomato Detection - Hybrid Method (R-G + G)"
_DEBUG_WINDOWS = ("Debug – Red R-G", "Debug – Green G", "Debug – Result")


def _open_camera(cam_id: int) -> cv2.VideoCapture:
    """Mở camera và áp dụng cấu hình mặc định."""
    cap = cv2.VideoCapture(cam_id)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT,  720)
    cap.set(cv2.CAP_PROP_FPS,           30)
    cap.set(cv2.CAP_PROP_BUFFERSIZE,     1)   # Giảm độ trễ
    return cap


def _find_cameras() -> list[int]:
    """Trả về danh sách chỉ số camera khả dụng (0-4)."""
    cameras = []
    for i in range(5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            cameras.append(i)
            cap.release()
    return cameras


def main() -> None:
    print("=" * 70)
    print("  TOMATO DETECTION - HYBRID METHOD (R-G + G)")
    print("=" * 70)

    # --- Bước 1: Tìm camera --------------------------------------------------
    available = _find_cameras()
    if not available:
        print("[ERROR] Không tìm thấy camera!")
        return
    print(f"[OK]    Camera khả dụng: {available}")

    # --- Bước 2: Khởi tạo ----------------------------------------------------
    cam_idx = 0
    cap     = _open_camera(available[cam_idx])

    create_control_window()

    print("\nPHÍM TẮT: q=Quit | c=Camera | s=Save | r=Reset | d=Debug | f=Filter")
    print("=" * 70)

    debug_mode       = False
    show_filter_info = False
    smooth_fps       = 0.0

    # --- Bước 3: Vòng lặp chính ----------------------------------------------
    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Không đọc được frame!")
            break

        get_trackbar_values()

        t0       = time.perf_counter()
        outputs  = process_frame(frame)
        dt       = time.perf_counter() - t0

        instant_fps = 1.0 / dt if dt > 0 else 0.0
        smooth_fps  = calculate_smooth_fps(instant_fps)

        # Hiển thị lưới chính
        grid = create_display_grid(outputs, smooth_fps)
        cv2.imshow(_WIN_MAIN, grid)

        # Cửa sổ debug (tuỳ chọn)
        if debug_mode:
            cv2.imshow(_DEBUG_WINDOWS[0], outputs["r_channel"])
            cv2.imshow(_DEBUG_WINDOWS[1], outputs["g_channel"])
            cv2.imshow(_DEBUG_WINDOWS[2], outputs["result"])

        # Thống kê trên console (tuỳ chọn)
        if show_filter_info:
            s = outputs["filtered_stats"]
            print(
                f"\r[INFO] FPS: {smooth_fps:.1f} | "
                f"Red: {s['red_before']}->{s['red_after']} | "
                f"Green: {s['green_before']}->{s['green_after']}",
                end="",
            )

        # --- Xử lý phím bấm --------------------------------------------------
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            print("\n[EXIT] Đang thoát...")
            break

        elif key == ord("c"):
            cap.release()
            cam_idx = (cam_idx + 1) % len(available)
            cap = _open_camera(available[cam_idx])
            circle_history["red"].clear()
            circle_history["green"].clear()
            fps_history.clear()
            print(f"\n[CAMERA] Chuyển sang camera ID: {available[cam_idx]}")

        elif key == ord("s"):
            filename = (
                f"tomato_{outputs['ripe_count']}R_{outputs['unripe_count']}G.png"
            )
            cv2.imwrite(filename, outputs["result"])
            print(f"\n[SAVED]  {filename}")

        elif key == ord("r"):
            print("\n[RESET]  Khôi phục tham số mặc định...")
            reset_trackbars()

        elif key == ord("d"):
            debug_mode = not debug_mode
            if not debug_mode:
                for win in _DEBUG_WINDOWS:
                    try:
                        cv2.destroyWindow(win)
                    except Exception:
                        pass
            print(f"\n[DEBUG]  {'ON' if debug_mode else 'OFF'}")

        elif key == ord("f"):
            show_filter_info = not show_filter_info
            if not show_filter_info:
                print()
            print(f"[FILTER] {'ON' if show_filter_info else 'OFF'}")

    # --- Bước 4: Dọn dẹp -----------------------------------------------------
    cap.release()
    cv2.destroyAllWindows()
    print("[OK]    Hoàn tất.")


if __name__ == "__main__":
    main()
