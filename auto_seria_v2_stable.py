"""
AutoSeria V2 - Phiên bản Tinh Gọn, Thực Chiến 100% cho Seria (Crystal of Atlan)
Hệ điều hành: Windows 10/11 | Độ phân giải: 1366x768 Cửa Sổ | Chế độ game: Mobile
Tích hợp:
- Đổi Nhân Vật Chuẩn Xác: Bấm Slot 2 không cuộn chuột để lần lượt đôn các con 2, 3, 4, 5, 6, 7.
- Ghép Nhanh & Chuẩn Bị Vào Trận:
    + Bỏ qua hoàn toàn dòng cảnh báo đỏ.
    + Đếm chính xác số người trong phòng (Dưới 4 người thì Bấm TỪ CHỐI để ghép lại, Đủ 4 người thì Spam CHUẨN BỊ vào trận ngay 100%).
- Chinh Phạt & Ngục Tối: Đầy đủ các bước Ghép Với Bot 4 người, nhận đôi quà, combo chiến đấu (1, 2, 3, 4, E).
- Daily (Tuyệt đối bỏ tách đồ): Phúc Lợi, Mua Pin, Hạm Đội, Hòm Thư, Sổ Tay.
- Hộp Tinh Thể & Vật Phẩm: Mua 2 Hộp Tinh Thể Kỳ Dị, Dùng Vé Sạp, Dùng Vé Mật (giữ 3.5s), Đổi 7 Chìa Raid.
"""

import sys
import os
import time
import math
import json
import base64
import ctypes
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.scrolledtext as scrolledtext

# BẬT CHẾ ĐỘ DPI AWARENESS CHO WINDOWS (CHỐNG GIẬT LAG KHI KÉO CỬA SỔ TOOL)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

import win32gui
import win32con
import win32api
import win32process
import pydirectinput
import cv2
import numpy as np
from PIL import ImageGrab

# Import templates vật phẩm
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
try:
    from item_templates_data import ITEM_TEMPLATES_B64, RAID_KEYS_META
except Exception:
    ITEM_TEMPLATES_B64 = {}
    RAID_KEYS_META = []

# Thiết lập pydirectinput an toàn
pydirectinput.FAILSAFE = False
pydirectinput.PAUSE = 0.04

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seria_v2_config.json")

# ==============================================================================
# BẢNG TỌA ĐỘ CHUẨN XÁC 100% (ĐÃ ĐƯỢC ĐO ĐẠC & KIỂM CHỨNG TẠI 1366x768)
# ==============================================================================
COORDS = {
    # --- Menu Đổi nhân vật & Sảnh ---
    "btn_menu": (1303, 412),               # Nút Menu mở rộng cạnh phải ở sảnh
    "btn_cai_dat_gear": (1338, 690),       # Bánh răng Cài Đặt (góc dưới phải)
    "btn_doi_nhan_vat": (1284, 712),       # Nút [Đổi Nhân Vật] trong popup Cài Đặt
    "btn_vao_game": (1117, 605),           # Nút to màu xanh [VÀO GAME] góc dưới phải (chuẩn 100%)

    # --- Tọa độ Slot Nhân Vật ---
    "slot_1": (216, 172),                  # Slot 1 (Đầu danh sách)
    "slot_char_1": (181, 167),             # Slot 1 sau khi kéo danh sách lên trên cùng
    "slot_2": (208, 264),                  # Slot 2 (VỊ TRÍ THAY THẾ: Bấm vào đây để lần lượt đổi sang 2, 3, 4, 5, 6, 7)
    "slot_3": (214, 369),                  # Slot 3 (Trang trên)
    "slot_4": (207, 469),                  # Slot 4 (Trang trên)
    "slot_5": (218, 567),                  # Slot 5 (Trang trên)
    "slot_6": (213, 668),                  # Slot 6 (Trang trên)

    # --- 5 Slot Cuối (Khi cuộn kịch đáy) ---
    "slot_8": (183, 307),                  # Đáy 1
    "slot_9": (192, 409),                  # Đáy 2
    "slot_10": (189, 499),                 # Đáy 3
    "slot_11": (209, 608),                 # Đáy 4
    "slot_12": (203, 704),                 # Đáy 5 (Acc 12 con)

    # --- Ải Chinh Phạt & Bảng Ghép 4 Người ---
    "btn_menu_chien_dau": (1308, 308),     # Nút Menu Chiến Đấu ở sảnh (tâm chuẩn kiếm chéo)
    "btn_khieu_chien": (780, 560),          # Nút Khiêu Chiến (tâm chuẩn thẻ chữ KHIÊU CHIẾN)
    "tab_chinh_phat_gioi_han": (149, 488), # Tab Chinh Phạt Giới Hạn bên trái
    "tab_boss_3": (1075, 452),             # Thẻ Boss 3
    "btn_nhan_doi_qua": (1036, 507),       # Nút Nhận Đôi Quà Chinh Phạt
    "btn_lap_doi_chinh_phat": (790, 585),  # Nút Lập Đội Chinh Phạt
    "btn_ghep_cap_nhanh": (835, 687),      # Nút Ghép Cặp Nhanh
    "btn_tu_choi": (537, 620),             # Nút Từ Chối (khi dưới 4 người - chuẩn 100%)
    "btn_chuan_bi": (866, 615),            # Nút Chuẩn Bị (khi đủ 4 người - chuẩn 100%)

    # --- Ải Ngục Tối ---
    "tab_tham_hiem": (371, 322),           # Tab Thám Hiểm (Ngục Tối)
    "btn_nhan_doi_qua_nguc": (761, 740),   # Nút Nhận Đôi Quà Ngục Tối
    "btn_khieu_chien_nhom": (963, 739),    # Nút Khiêu Chiến Nhóm Ngục Tối

    # --- Cày Clone Vàng (Thánh Đường Băng -> Đại Tế Ác Hóa) ---
    "thanh_duong_bang": (142, 526),        # Thẻ Thánh Đường Băng trong Thám Hiểm
    "dai_te_ac_hoa": (405, 479),           # Thẻ Đại Tế Ác Hóa
    "khieu_chien_nhom_dai_te": (799, 581), # Nút Khiêu Chiến Nhóm Đại Tế Ác Hóa
    "btn_khieu_chien_dinh_huong": (1255, 721), # Nút KHIÊU CHIẾN đỏ trong màn Ghép Định Hướng

    # --- Cõi Hư Không (Khe Nứt) ---
    "tab_coi_hu_khong": (147, 364),        # Tab Cõi Hư Không bên trái
    "card_khe_nut": (802, 299),            # Thẻ Khe Nứt
    "btn_lap_doi_khe": (911, 697),         # Nút Lập Đội Khe Nứt
    "btn_ghep_cap_nhanh_khe": (826, 674),  # Nút Ghép Cặp Nhanh Khe Nứt
    "btn_chuan_bi_khe": (892, 621),        # Nút Chuẩn Bị Khe Nứt

    # --- Trong Ải & Thoát Về Sảnh ---
    "tap_dong_qua": (683, 720),            # Vùng tap an toàn gần đáy để tắt bảng quà/Rank S
    "btn_cua_thoat_ai": (765, 72),         # Icon Cửa Thoát Ải [-> chính giữa mép trên (dự phòng khi ESC lỗi)
    "btn_xac_nhan_thoat_ai": (880, 525),   # Nút xanh [XÁC NHẬN] trên popup GỢI Ý thoát ải (chuẩn y=525)

    # --- Cửa Hàng & Mua 2 Hộp Tinh Thể Kỳ Dị + Giấy Phép Hạm Đội ---
    "btn_cua_hang": (1155, 86),            # Cửa Hàng ở Sảnh
    "btn_doi_diem": (96, 562),             # Mục [Đổi Điểm] bên trái Cửa Hàng
    "tab_doi_ham_doi": (836, 125),         # Tab [Đổi Hạm Đội] trong Đổi Điểm
    "hop_the_ky_di_1": (477, 224),         # Ô Hộp Tinh Thể 1
    "hop_the_ki_di_2": (751, 241),         # Ô Hộp Tinh Thể 2
    "btn_tang_hop_the": (1220, 662),       # Dấu [+] tăng số lượng hộp
    "btn_tang_ve_phep": (1220, 662),       # Dấu [+] tăng số lượng vé Chinh Phạt / Ngục Tối (giống hộp)
    "btn_bam_mua_hop_the": (1118, 736),    # Nút [Mua] hộp
    "btn_mua_giay_phep": (1118, 736),      # Nút [Mua] giấy phép (giống hộp)
    "btn_xac_nhan_mua_hop": (891, 524),    # Nút [Xác Nhận] mua hộp / giấy phép

    # --- Đổi 8 Chìa Khóa Raid (Túi Đồ -> Mở Hộp) ---
    "mo_hop_tinh_the": (1128, 661),        # Nút [Mở Nhiều] Hộp Tinh Thể (tâm chuẩn)
    "key_l8": (425, 422),                  # Chìa L8
    "key_t8": (584, 425),                  # Chìa T8
    "key_s8": (733, 424),                  # Chìa S8
    "key_h4": (889, 425),                  # Chìa H4
    "key_k8": (1043, 425),                 # Chìa K8
    "key_d8": (428, 496),                  # Chìa D8
    "key_q8": (580, 495),                  # Chìa Q8
    "key_v8": (736, 496),                  # Chìa V8
    "btn_doi_chia": (813, 631),            # Nút [Đổi] chìa
    "btn_xac_nhan_doi_chia": (854, 528),   # Nút [Xác nhận đổi chìa]
    "xac_nhan_dung_chia": (872, 525),      # Nút [Xác nhận dùng chìa khóa]

    # --- Túi Đồ & Vật Phẩm ---
    "btn_tui_do": (807, 705),              # Nút Túi Đồ ở sảnh
    "tab_tieu_hao_bag": (1303, 72),        # Ô thứ 4: Tab Bình Thuốc (Tiêu Hao trong Túi Đồ)

    # --- Daily Chuẩn Xác 100% (TUYỆT ĐỐI BỎ TÁCH ĐỒ) ---
    # 1. Phúc Lợi Ngày (Trong Cửa Hàng)
    "tab_goi_qua": (110, 282),             # Tab Gói Quà bên trái Cửa Hàng
    "tab_goi_tuan": (735, 124),            # Tab Gói Quà Tuần ở giữa
    "btn_phuc_loi_ngay": (1007, 249),      # Nút Nhận Phúc Lợi Ngày
    # 2. Dùng Pin Thể Lực
    "btn_pin_2": (215, 87),                # Icon Pin thể lực trên thanh trạng thái
    "btn_dung_pin": (898, 429),            # Nút [Dùng] trong bảng Pin
    "btn_nut_tat": (1005, 213),            # Nút [X] tắt popup Pin
    "btn_close_x_nho": (1104, 250),        # Nút [X] tắt popup nhỏ
    # 3. Điểm Danh Hạm Đội
    "btn_ham_doi": (1234, 327),            # Mục Hạm Đội trong Menu
    "icon_check_in_ham": (316, 720),       # Icon Điểm danh góc dưới Hạm Đội
    "btn_checkin_mien_phi": (995, 601),    # Nút Điểm Danh Miễn Phí
    "btn_thoat_diem_danh": (1164, 172),    # Nút [X] thoát popup điểm danh
    # 4. Nhận Hòm Thư
    "btn_thu": (1336, 621),                # Mục Hòm Thư trong Menu
    "btn_nhan_thu": (330, 728),            # Nút [Nhận Toàn Bộ] Thư
    "btn_close_popup": (1258, 226),        # Nút tắt popup nhận thư
    # 5. Kho (Nạp Vàng, Rút Vàng & Gộp Đồ Nhanh)
    "btn_kho": (1064, 748),                # Nút Kho ở sảnh
    "btn_nap_vang": (667, 749),            # Nút Nạp Vàng trong Kho
    "btn_rut_vang": (860, 752),            # Nút Rút Vàng trong Kho
    "btn_nap_vang_thuong": (820, 360),     # Bấm nạp/rút vàng thường
    "btn_nap_vang_khoa": (818, 415),       # Bấm nạp vàng khóa
    "btn_cho_vao": (763, 521),             # Nút Cho Vào / Xác nhận rút
    "btn_cong_don_nhanh": (1243, 749),     # Nút Gộp / Cộng Dồn Nhanh
    "btn_kho_tai_khoan": (758, 75),        # Tab Kho Tài Khoản
    "btn_tat_kho": (946, 411),             # Nút đóng kho
    # 5b. Gửi Bán Vàng (Menu -> Gửi Bán -> Bán Vàng)
    "btn_gui_ban": (1235, 401),            # Mục Gửi Bán trong Menu (ESC)
    "tab_ban_vang": (661, 116),            # Tab/nút Bán Vàng trong Gửi Bán
    "btn_vang_gui_ban": (1137, 728),       # Nút Vàng Gửi Bán
    "btn_xac_nhan_ban_vang": (880, 525),   # Nút Xác Nhận Bán Vàng
    # 6. Quà Sổ Tay
    "icon_so_tay": (1301, 252),            # Icon Sổ Tay ở sảnh
    "btn_tui_qua_so_tay": (1282, 325),     # Nút túi quà nhận nhanh
    "btn_qua_20": (789, 655),              # Mốc nhận quà 20
    "btn_qua_60": (1056, 655),             # Mốc nhận quà 60
    "btn_qua_80": (1186, 651),             # Mốc nhận quà 80
    "btn_qua_100": (1320, 653),            # Mốc nhận quà 100
    "btn_thoat_so": (37, 64),              # Nút thoát giao diện sổ tay / đóng bản đồ

    # --- Bản Đồ & Di Chuyển Thương Hội (Gulrad) ---
    "btn_map_the_gioi": (1178, 714),       # Nút [Map Thế Giới] khi đang ở Map Khu Vực
    "mien_hu_khong": (485, 561),           # Điểm dịch chuyển [Miền Hư Không] trên Map Thế Giới
    "btn_phuc_loi_sanh": (1090, 82),       # Nút Phúc Lợi ở Sảnh (mở danh sách Nhận Finni)
    "btn_like_hien_tai": (1198, 522),      # Nút [Like hiện tại] trong mục Nhận Finni
    "btn_xac_nhan_thuong_hoi": (876, 520), # Nút [Xác nhận đến Thương Hội]
    "btn_sap_thuong_hoi": (1056, 376),     # Nút [Thương Hội] trên bảng tương tác NPC Gulrad
    "tab_thuong_hoi_mua": (461, 147),      # Tab [Mua] trong Sạp Thương Hội
    "tab_thuong_hoi_quyen_gop": (576, 141),# Tab [Quyên góp] trong Sạp Thương Hội
    "btn_tang_sl_thuong_hoi": (1190, 651), # Nút [+] tăng số lượng vật phẩm Thương Hội
    "btn_tra_tien_thuong_hoi": (1091, 720),# Nút [Trả tiền / Mua] Thương Hội
    "btn_xac_nhan_mua_thuong_hoi": (881, 526), # Nút [Xác nhận mua] vật phẩm Thương Hội

    # --- Sự Kiện 50 Clone (Cici 1..6 -> Tạo NV -> Ngoại Ô -> Nhập Mã Mời) ---
    "cici_main_bar": (683, 622),           # Dòng tên server Cici ở màn hình ngoài
    "cici_tab_vietnam": (95, 290),         # Tab [Việt Nam] trong LIST SERVER
    "cici_1": (482, 157),                  # Cici 01
    "cici_2": (957, 156),                  # Cici 02
    "cici_3": (482, 241),                  # Cici 03
    "cici_4": (957, 241),                  # Cici 04
    "cici_5": (482, 326),                  # Cici 05
    "cici_6": (957, 326),                  # Cici 06
    "solaplay_acc_1": (660, 265),          # Tài khoản đầu tiên trong bảng solaplay
    "thay_roi_quy": (77, 434),             # Logo Class Thầy Rối Quỷ (liềm đỏ)
    "tao_nv_bat_dau": (1110, 622),         # Nút BẮT ĐẦU khi tạo nhân vật
    "dat_ten_input": (683, 510),           # Ô Nhấn nhập chữ (Đặt tên)
    "dat_ten_xac_dinh": (683, 582),        # Nút XÁC ĐỊNH (Đặt tên)
    "esc_trang_bi": (1160, 145),           # Mục TRANG BỊ trong menu ESC
    "ao_khoi_dau": (1000, 195),            # Ô Áo Khởi Đầu trong túi Trang Bị
    "trang_bi_mac": (740, 625),            # Nút MẶC trang bị
    "tham_hiem_ngoai_o": (452, 462),       # Thẻ ải 1-1 Ngoại Ô trong Thám Hiểm
    "khieu_chien_don": (1020, 560),        # Nút KHIÊU CHIẾN ĐƠN (Ngoại Ô)
    "icon_hoat_dong": (510, 38),           # Icon Hoạt Động (Hộp quà) trên thanh trên thị trấn
    "tab_ban_be_dong_hanh": (105, 560),    # Tab Bạn Bè Đồng Hành trong Hoạt Động
    "btn_khoa_ma_moi": (1207, 173),        # Nút KHÓA MÃ MỜI
    "input_ma_moi": (560, 382),            # Ô nhập mã mời
    "btn_dan_ma_moi": (942, 382),          # Nút DÁN mã mời
    "btn_chap_nhan_ma": (691, 530),        # Nút CHẤP NHẬN mã mời
    "btn_xac_nhan_ma": (884, 495),         # Nút XÁC NHẬN nhận lời mời
}


class SeriaEngineV2:
    """Bộ điều khiển lõi siêu tinh gọn, thực chiến 100%."""

    def __init__(self, log_callback=None):
        self.log_cb = log_callback or print
        self.game_hwnd = None
        self.is_running = False
        self.is_paused = False
        self.templates = {}
        self._load_templates()
        self.delay_multiplier = 1.0
        self.speed_mode = '⚖ Chuẩn (1.0x)'
        self.filter_bots_cp_nt = False  # False = CP & Ngục vào ngay không từ chối; Cõi luôn lọc 4 Bot
        self.so_tay_detected_during_exit = False
        self.auto_skill_cp_nt = False   # True = Tự đánh skill (1,2,3,4,Q,V) khi chờ Boss ở CP & Ngục Tối
        self.cam_px_per_deg = 2.1
        self.cam_sign = 1
        self.cam_use_rel = False
        self._bb_lock = threading.Lock()
        self._bb_dir = os.path.join(_SCRIPT_DIR, "debug_logs")
        self._bb_log_path = os.path.join(self._bb_dir, "last_run.log")
        self._bb_active = False
        self._bb_hb_idx = 0
        self._bb_evt_idx = 0
        self._bb_last_evt_ts = 0.0
        self._bb_hb_thread = None

    def blackbox_start(self, label="FullAuto"):
        """Khởi tạo Hộp Đen ghi log + chụp nhịp tim 12s/lần + chụp khi có bất thường."""
        try:
            os.makedirs(self._bb_dir, exist_ok=True)
            prev_log = os.path.join(self._bb_dir, "prev_run.log")
            if os.path.exists(self._bb_log_path):
                try:
                    if os.path.exists(prev_log):
                        os.remove(prev_log)
                    os.replace(self._bb_log_path, prev_log)
                except Exception:
                    pass
            for fn in os.listdir(self._bb_dir):
                if fn.startswith(("hb_", "evt_")) and fn.endswith((".jpg", ".png")):
                    try:
                        os.remove(os.path.join(self._bb_dir, fn))
                    except Exception:
                        pass
            with self._bb_lock:
                self._bb_hb_idx = 0
                self._bb_evt_idx = 0
                self._bb_last_evt_ts = 0.0
                self._bb_active = True
                with open(self._bb_log_path, "w", encoding="utf-8") as f:
                    f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] === BLACKBOX START ({label}) ===\n")
            if not (self._bb_hb_thread and self._bb_hb_thread.is_alive()):
                self._bb_hb_thread = threading.Thread(target=self._blackbox_heartbeat_loop, daemon=True)
                self._bb_hb_thread.start()
        except Exception:
            pass

    def blackbox_stop(self):
        try:
            with self._bb_lock:
                if self._bb_active:
                    self._bb_active = False
                    with open(self._bb_log_path, "a", encoding="utf-8") as f:
                        f.write(f"[{time.strftime('%H:%M:%S')}] === BLACKBOX STOP ===\n")
        except Exception:
            pass

    def _blackbox_grab_jpg(self, filename):
        try:
            out_path = os.path.join(self._bb_dir, filename)
            img = ImageGrab.grab(bbox=(0, 0, 1366, 768))
            img.save(out_path, format="JPEG", quality=75)
            return True
        except Exception:
            return False

    def _blackbox_heartbeat_loop(self):
        next_ts = time.time() + 6.0
        while self._bb_active and self.is_running:
            now = time.time()
            if now >= next_ts:
                fname = f"hb_{self._bb_hb_idx % 20:02d}.jpg"
                if self._blackbox_grab_jpg(fname):
                    self._bb_hb_idx += 1
                    self.blackbox_write_log(f"[HB] -> {fname}", allow_snap=False)
                next_ts = time.time() + 12.0
            time.sleep(1.0)

    def blackbox_write_log(self, text, allow_snap=True):
        if not self._bb_active:
            return
        msg = str(text)
        ts = f"{time.strftime('%H:%M:%S')}.{int((time.time() % 1) * 1000):03d}"
        snap_note = ""
        if allow_snap and self.is_running and self._bb_evt_idx < 80:
            kws = ("[!", "Thử lại", "Hủy", "Dự phòng", "CHỐNG", "quá thời gian",
                   "Hết ", "Kẹt", "HỒI SINH", "chưa vào", "Popup", "Lỗi", "Cảnh báo")
            if any(k in msg for k in kws):
                now = time.time()
                if now - self._bb_last_evt_ts >= 2.5:
                    self._bb_last_evt_ts = now
                    self._bb_evt_idx += 1
                    fname = f"evt_{self._bb_evt_idx:03d}.jpg"
                    if self._blackbox_grab_jpg(fname):
                        snap_note = f" [SNAP -> {fname}]"
        try:
            with self._bb_lock:
                with open(self._bb_log_path, "a", encoding="utf-8") as f:
                    f.write(f"[{ts}] {msg}{snap_note}\n")
        except Exception:
            pass

    def log(self, text):
        self.log_cb(str(text))

    def _decode_b64_img(self, b64_str):
        if not b64_str:
            return None
        try:
            arr = np.frombuffer(base64.b64decode(b64_str), np.uint8)
            return cv2.imdecode(arr, cv2.IMREAD_COLOR)
        except Exception:
            return None

    def _load_templates(self):
        """Giải mã toàn bộ template Base64 thành ảnh OpenCV."""
        for name, b64_str in ITEM_TEMPLATES_B64.items():
            img = self._decode_b64_img(b64_str)
            if img is not None:
                self.templates[name] = img

    # --------------------------------------------------------------------------
    # THAO TÁC CỬA SỔ & PHÍM NÓNG
    # --------------------------------------------------------------------------
    def lock_game_window(self):
        """Tìm và ghim cửa sổ game về (0, 0) chuẩn 1366x768 (TUYỆT ĐỐI BỎ QUA TOOL)."""
        hwnd_found = None
        my_pid = os.getpid()

        def enum_cb(h, _):
            nonlocal hwnd_found
            try:
                if not win32gui.IsWindowVisible(h):
                    return True

                _, pid = win32process.GetWindowThreadProcessId(h)
                if pid == my_pid:
                    return True

                title = win32gui.GetWindowText(h)
                if not title:
                    return True

                t_lower = title.lower()
                if "autoclick" in t_lower or "autoseria" in t_lower:
                    return True

                is_iconic = win32gui.IsIconic(h)
                rect = win32gui.GetWindowRect(h)
                w = rect[2] - rect[0]
                h_len = rect[3] - rect[1]

                if "crystal of atlan" in t_lower or t_lower == "seria":
                    if is_iconic or (w > 400 and h_len > 300):
                        hwnd_found = h
                        return False

                import psutil
                pname = psutil.Process(pid).name().lower()
                if pname in ["seria.exe", "crystal of atlan.exe"]:
                    if is_iconic or (w > 400 and h_len > 300):
                        hwnd_found = h
                        return False
            except Exception:
                pass
            return True

        try:
            win32gui.EnumWindows(enum_cb, None)
        except Exception:
            pass

        if not hwnd_found:
            self.log("[!] Chưa tìm thấy cửa sổ game 'Crystal of Atlan'! Hãy mở game trước.")
            return None

        self.game_hwnd = hwnd_found
        try:
            if win32gui.IsIconic(hwnd_found):
                win32gui.ShowWindow(hwnd_found, win32con.SW_RESTORE)
                time.sleep(0.3)
            self.force_foreground()
            time.sleep(0.2)
            win32gui.SetWindowPos(hwnd_found, win32con.HWND_TOP, 0, 0, 0, 0, win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
            self.log("[OK] Đã ghim cửa sổ game về góc (0, 0) (Kích thước gốc 1366x768).")
            return hwnd_found
        except Exception as e:
            self.log(f"[!] Lỗi ghim cửa sổ game: {e}")
            return None

    def force_foreground(self):
        """
        Kéo cửa sổ game lên trên cùng bằng AttachThreadInput (TUYỆT ĐỐI KHÔNG bấm phím ALT
        để tránh khóa/ẩn con trỏ chuột trong Crystal of Atlan). Tự tìm lại cửa sổ nếu mất handle.
        """
        if not self.game_hwnd or not win32gui.IsWindow(self.game_hwnd):
            self.lock_game_window()
            if not self.game_hwnd or not win32gui.IsWindow(self.game_hwnd):
                return
        try:
            cur_fg = win32gui.GetForegroundWindow()
            if cur_fg == self.game_hwnd:
                return

            if win32gui.IsIconic(self.game_hwnd):
                win32gui.ShowWindow(self.game_hwnd, win32con.SW_RESTORE)
                time.sleep(0.15)

            user32 = ctypes.windll.user32
            cur_tid = win32api.GetCurrentThreadId()
            fg_tid = win32process.GetWindowThreadProcessId(cur_fg)[0] if cur_fg else 0
            game_tid = win32process.GetWindowThreadProcessId(self.game_hwnd)[0]

            attached_fg = False
            attached_game = False
            try:
                if fg_tid and fg_tid != cur_tid:
                    attached_fg = bool(user32.AttachThreadInput(cur_tid, fg_tid, True))
                if game_tid and game_tid != cur_tid and game_tid != fg_tid:
                    attached_game = bool(user32.AttachThreadInput(cur_tid, game_tid, True))

                win32gui.BringWindowToTop(self.game_hwnd)
                win32gui.ShowWindow(self.game_hwnd, win32con.SW_SHOW)
                win32gui.SetForegroundWindow(self.game_hwnd)
            finally:
                if attached_game:
                    user32.AttachThreadInput(cur_tid, game_tid, False)
                if attached_fg:
                    user32.AttachThreadInput(cur_tid, fg_tid, False)

            time.sleep(0.10)
        except Exception:
            try:
                win32gui.BringWindowToTop(self.game_hwnd)
                win32gui.SetForegroundWindow(self.game_hwnd)
            except Exception:
                pass

    def activate_game_input(self):
        """Kích hoạt cửa sổ game bằng phím Space nhẹ (không click chuột tránh bấm nhầm NPC/chat/nút ở Sảnh)."""
        self.force_foreground()
        time.sleep(0.20)
        self.press_key('space', hold=0.10, delay=0.30)

    def check_hotkeys(self):
        if win32api.GetAsyncKeyState(win32con.VK_F5) & 0x8000:
            self.is_paused = not self.is_paused
            state = "TẠM DỪNG (PAUSED)" if self.is_paused else "TIẾP TỤC (RESUMED)"
            self.log(f"\n[HOTKEY F5] Tool {state}")
            time.sleep(0.4)

        if win32api.GetAsyncKeyState(win32con.VK_F12) & 0x8000:
            self.is_running = False
            self.log("\n[HOTKEY F12] Đã bấm dừng khẩn cấp!")
            raise KeyboardInterrupt("Stop requested via F12")

        while self.is_paused and self.is_running:
            time.sleep(0.2)
            if win32api.GetAsyncKeyState(win32con.VK_F12) & 0x8000:
                self.is_running = False
                self.is_paused = False
                self.log("\n[HOTKEY F12] Đã bấm dừng khẩn cấp!")
                raise KeyboardInterrupt("Stop requested via F12")
            if win32api.GetAsyncKeyState(win32con.VK_F5) & 0x8000:
                self.is_paused = False
                self.log("\n[HOTKEY F5] Tool TIẾP TỤC (RESUMED)")
                time.sleep(0.4)
                break

    # --------------------------------------------------------------------------
    # THAO TÁC CLICK & PHÍM DỨT KHOÁT
    # --------------------------------------------------------------------------
    def set_speed_mode(self, mode_str):
        """Điều chỉnh tốc độ thao tác: ⚡ Nhanh (0.75x) | ⚖ Chuẩn (1.0x) | 🛡 Chậm / An Toàn (1.30x)"""
        self.speed_mode = str(mode_str)
        if "Nhanh" in self.speed_mode or "0.75" in self.speed_mode:
            self.delay_multiplier = 0.75
            self.log(f"-> Tốc độ thao tác: ⚡ Nhanh (hệ số delay 0.75x)")
        elif "Chậm" in self.speed_mode or "1.3" in self.speed_mode:
            self.delay_multiplier = 1.30
            self.log(f"-> Tốc độ thao tác: 🛡 Chậm / An Toàn (hệ số delay 1.30x)")
        else:
            self.delay_multiplier = 1.0
            self.log(f"-> Tốc độ thao tác: ⚖ Chuẩn (hệ số delay 1.0x)")

    def _move_cursor_exact(self, x, y):
        """Đưa con trỏ tới đúng (x, y) + nhích 1px tương đối (tránh lệch chuột ảo trên Hyper-V VM)."""
        ix, iy = int(x), int(y)
        win32api.SetCursorPos((ix, iy))
        try:
            win32api.mouse_event(win32con.MOUSEEVENTF_MOVE, 1, 0, 0, 0)
            win32api.SetCursorPos((ix, iy))
        except Exception:
            pass

    def click(self, x, y, delay=1.5, move_wait=0.30, label=None, clicks=1):
        """
        Di chuyển tới tọa độ -> DỪNG LẠI tại tọa độ (move_wait >= 0.28s) để game nhận hover
        -> Bấm dứt khoát (down 0.08s, up) -> Chờ delay.
        """
        self.check_hotkeys()
        self.force_foreground()

        # Cưỡng chế nhả chuột trước khi click để chống kẹt chuột ảo
        try:
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        except Exception:
            pass

        # 1. Đưa con trỏ tới đúng tọa độ
        self._move_cursor_exact(x, y)

        # 2. DỪNG LẠI TẠI TỌA ĐỘ để game nhận diện con trỏ và nút bấm (chống lướt qua)
        eff_mult = getattr(self, "delay_multiplier", 1.0)
        base_wait = max(0.20, move_wait) if move_wait > 0 else 0
        wait_time = base_wait * eff_mult if base_wait > 0 else 0
        if wait_time > 0:
            time.sleep(wait_time)

        # 3. Bấm dứt khoát (mặc định 1 lần, hoặc clicks lần nếu được chỉ định)
        num_clicks = max(1, clicks)
        lbl_text = f" [{label}]" if label else ""
        eff_delay = delay * eff_mult
        if num_clicks > 1:
            self.log(f"-> Click x{num_clicks} ({x:4d}, {y:4d}){lbl_text} (dừng {wait_time:.2f}s, chờ {eff_delay:.1f}s)")
        else:
            self.log(f"-> Click ({x:4d}, {y:4d}){lbl_text} (dừng {wait_time:.2f}s, chờ {eff_delay:.1f}s)")

        for c_idx in range(num_clicks):
            self.check_hotkeys()
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.08)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            if c_idx < num_clicks - 1:
                time.sleep(max(0.08, 0.15 * eff_mult))

        start_t = time.time()
        while time.time() - start_t < eff_delay:
            self.check_hotkeys()
            time.sleep(0.06)

    def spam_click(self, x, y, count=6, interval=0.12, label=None):
        """Spam click liên tục dứt khoát tại 1 tọa độ."""
        self.check_hotkeys()
        self.force_foreground()
        try:
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        except Exception:
            pass
        self._move_cursor_exact(x, y)
        time.sleep(0.15)
        lbl_text = f" [{label}]" if label else ""
        self.log(f"-> Spam click x{count} ({x}, {y}){lbl_text}...")
        for _ in range(count):
            self.check_hotkeys()
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.05)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(interval)

    def mouse_drag(self, start_x, start_y, end_x, end_y, steps=15, step_delay=0.02, post_wait=0.4, label=None):
        """Kéo giữ chuột trái từ (start_x, start_y) tới (end_x, end_y) mượt mà để cuộn danh sách."""
        self.check_hotkeys()
        self.force_foreground()
        lbl_text = f" [{label}]" if label else ""
        self.log(f"-> Kéo giữ chuột từ ({start_x}, {start_y}) tới ({end_x}, {end_y}){lbl_text}...")
        win32api.SetCursorPos((start_x, start_y))
        pydirectinput.moveTo(start_x, start_y)
        time.sleep(0.15)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.08)
        try:
            for s in range(1, steps + 1):
                self.check_hotkeys()
                cur_x = int(start_x + (end_x - start_x) * (s / steps))
                cur_y = int(start_y + (end_y - start_y) * (s / steps))
                win32api.SetCursorPos((cur_x, cur_y))
                pydirectinput.moveTo(cur_x, cur_y)
                time.sleep(step_delay)
            time.sleep(0.08)
        finally:
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        time.sleep(post_wait)

    def click_coord(self, coord_name, delay=1.5, move_wait=0.28, clicks=1):
        if coord_name not in COORDS:
            self.log(f"[!] Cảnh báo: Tọa độ '{coord_name}' không tồn tại!")
            return
        x, y = COORDS[coord_name]
        self.click(x, y, delay=delay, move_wait=move_wait, label=coord_name, clicks=clicks)

    def press_key(self, key_char, hold=0.18, delay=0.3):
        self.check_hotkeys()
        self.force_foreground()
        pydirectinput.keyDown(key_char)
        time.sleep(hold)
        pydirectinput.keyUp(key_char)
        eff_mult = getattr(self, "delay_multiplier", 1.0)
        if delay > 0:
            time.sleep(delay * eff_mult)

    def press_esc(self, delay=1.5):
        self.check_hotkeys()
        self.force_foreground()
        win32api.keybd_event(win32con.VK_ESCAPE, 0, 0, 0)
        time.sleep(0.10)
        win32api.keybd_event(win32con.VK_ESCAPE, 0, win32con.KEYEVENTF_KEYUP, 0)
        eff_mult = getattr(self, "delay_multiplier", 1.0)
        eff_delay = delay * eff_mult
        self.log(f"-> Phím ESC (chờ {eff_delay:.1f}s)")
        time.sleep(eff_delay)

    def move_forward_continuous(self, seconds=20.0, press_p_interval=0.0):
        """
        Giữ phím W di chuyển thẳng liên tục trong `seconds` giây.
        Nếu `press_p_interval > 0`, xen kẽ bấm phím P bỏ qua cutscene trong lúc giữ W.
        """
        self.check_hotkeys()
        self.force_foreground()
        self.log(f"-> Di chuyển thẳng liên tục (giữ W) trong {seconds:.1f}s...")
        pydirectinput.keyDown("w")
        try:
            start_t = time.time()
            last_p = 0.0
            while time.time() - start_t < seconds:
                if win32api.GetAsyncKeyState(win32con.VK_F5) & 0x8000:
                    pydirectinput.keyUp("w")
                    self.check_hotkeys()
                    self.force_foreground()
                    pydirectinput.keyDown("w")
                else:
                    self.check_hotkeys()
                now = time.time()
                if press_p_interval > 0 and (now - last_p) >= press_p_interval:
                    pydirectinput.keyDown("p")
                    time.sleep(0.06)
                    pydirectinput.keyUp("p")
                    last_p = now
                time.sleep(0.15)
        finally:
            try:
                pydirectinput.keyUp("w")
            except Exception:
                pass
        time.sleep(0.2)

    def move_forward(self, seconds=1.5):
        self.move_forward_continuous(seconds=seconds)

    def activate_hoverboard(self, hold_seconds=3.0):
        """Giữ phím Shift trong `hold_seconds` giây để triệu hồi / khởi động ván bay."""
        self.check_hotkeys()
        self.force_foreground()
        self.log(f"-> Khởi động ván bay: Giữ phím [Shift] {hold_seconds:.1f}s...")
        pydirectinput.keyDown("shift")
        try:
            start_t = time.time()
            while time.time() - start_t < hold_seconds:
                self.check_hotkeys()
                time.sleep(0.05)
        finally:
            pydirectinput.keyUp("shift")
        time.sleep(0.5)

    def fly_forward_hoverboard(self, seconds=4.0):
        """Giữ W và dấu cách (Space) liên tục để ván bay lướt trên không trong `seconds` giây."""
        self.check_hotkeys()
        self.force_foreground()
        self.log(f"-> Ván bay: Giữ [W + Space] bay liên tục trên không trong {seconds:.1f}s...")
        pydirectinput.keyDown("w")
        pydirectinput.keyDown("space")
        try:
            start_t = time.time()
            while time.time() - start_t < seconds:
                self.check_hotkeys()
                time.sleep(0.05)
        finally:
            pydirectinput.keyUp("space")
            pydirectinput.keyUp("w")
        time.sleep(0.3)

    def find_arrow_portal(self, screen=None):
        """
        Dò tìm Mũi Tên Chỉ Xuống (2 mũi tên hoặc 3 mũi tên) / Trụ sáng Ô Xanh mở ải.
        Trả về: (found, target_x, target_y, score)
        """
        if screen is None:
            screen = self.capture_screen()
        if screen is None:
            return False, 0, 0, 0.0

        h, w = screen.shape[:2]
        # Mở rộng vùng quét: từ 10% đến 95% chiều cao và 10% đến 90% chiều rộng sàn đấu
        roi_y1 = int(h * 0.10)
        roi_y2 = int(h * 0.95)
        roi_x1 = int(w * 0.10)
        roi_x2 = int(w * 0.90)
        roi = screen[roi_y1:roi_y2, roi_x1:roi_x2]

        best_score = 0.0
        best_pos = None

        # Quét lần lượt các mẫu: 2 mũi tên, 3 mũi tên, trụ sáng
        for tpl_name in ["arrow_portal_2", "arrow_portal_3", "tru_sang_mo_ai"]:
            tpl = self.templates.get(tpl_name)
            if tpl is None:
                continue
            # Dải tỷ lệ scale linh hoạt từ xa (0.35) đến gần (1.10)
            for s in [0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 1.0, 1.10]:
                tw = int(tpl.shape[1] * s)
                th = int(tpl.shape[0] * s)
                if tw > roi.shape[1] or th > roi.shape[0] or tw < 15 or th < 15:
                    continue
                resized = cv2.resize(tpl, (tw, th), interpolation=cv2.INTER_AREA)
                res = cv2.matchTemplate(roi, resized, cv2.TM_CCOEFF_NORMED)
                min_v, max_v, min_l, max_l = cv2.minMaxLoc(res)
                if max_v > best_score:
                    best_score = max_v
                    gx = roi_x1 + max_l[0] + tw // 2
                    gy = roi_y1 + max_l[1] + int(th * 0.85)  # Điểm chạm mặt sàn
                    best_pos = (gx, gy)

        if best_score >= 0.48 and best_pos:
            return True, best_pos[0], best_pos[1], best_score
        return False, 0, 0, best_score

    def release_movement_keys(self):
        """Nhả toàn bộ phím di chuyển W, A, S, D, Space, Shift."""
        for k in ['w', 'a', 's', 'd', 'space', 'shift']:
            try:
                pydirectinput.keyUp(k)
            except Exception:
                pass

    def step_into_portal(self):
        """
        Quét tìm Mũi Tên Ô Xanh chính diện và bước vào ô trong 1.5s (KHÔNG XOAY CHUỘT).
        Quét đa khung hình (tối đa 4 lần trong 1.0s) để bắt trúng khoảnh khắc phát sáng rực rỡ nhất.
        """
        self.check_hotkeys()
        self.force_foreground()
        self.log("-> Quét tìm Mũi Tên Ô Xanh chính diện (đa khung hình)...")

        found = False
        tx, ty = 0, 0
        best_score = 0.0
        last_screen = None

        for attempt in range(4):
            self.check_hotkeys()
            last_screen = self.capture_screen()
            f, x, y, score = self.find_arrow_portal(last_screen)
            if f and score > best_score:
                found = True
                tx, ty = x, y
                best_score = score
                if best_score >= 0.70:
                    break
            time.sleep(0.20)

        if found:
            w_screen = last_screen.shape[1] if last_screen is not None else 1366
            char_x = int(w_screen * 0.50)
            dx = tx - char_x
            self.log(f"-> Thấy Mũi Tên Ô Xanh tại ({tx}, {ty}), lệch dx={dx}px (score={best_score:.2f})")
            if dx < -40:
                self.log("-> Lệch trái: Bấm [W + A] 1.5s bước vào ô...")
                pydirectinput.keyDown("w")
                pydirectinput.keyDown("a")
                time.sleep(1.5)
                pydirectinput.keyUp("a")
                pydirectinput.keyUp("w")
            elif dx > 40:
                self.log("-> Lệch phải: Bấm [W + D] 1.5s bước vào ô...")
                pydirectinput.keyDown("w")
                pydirectinput.keyDown("d")
                time.sleep(1.5)
                pydirectinput.keyUp("d")
                pydirectinput.keyUp("w")
            else:
                self.log("-> Chính diện: Bấm [W] 1.5s bước thẳng vào ô...")
                self.move_forward(seconds=1.5)
            self.log("[OK] Đã bước vào Ô Xanh!")
            return True
        else:
            self.log("-> Chưa thấy rõ Mũi Tên Ô Xanh: Bấm nhẹ [W] 1.0s tiếp cận sảnh mở...")
            self.move_forward(seconds=1.0)
            return False

    def walk_into_portal(self, max_seconds=6.0):
        """
        Dò tìm Mũi Tên Ô Xanh chính diện và dùng W, A, D bước thẳng vào ô mở ải (KHÔNG XOAY CHUỘT).
        """
        self.check_hotkeys()
        self.force_foreground()
        start_t = time.time()
        w_screen, h_screen = 1366, 768

        try:
            while time.time() - start_t < max_seconds:
                self.check_hotkeys()
                screen = self.capture_screen()
                if screen is not None:
                    h_screen, w_screen = screen.shape[:2]

                found, tx, ty, score = self.find_arrow_portal(screen)

                if not found:
                    # Nếu chưa phát hiện, tiến nhẹ W 0.30s xem có vào tầm nhìn không
                    self.log(f"-> Đang quét Mũi Tên Ô Xanh chính diện (score={score:.2f})...")
                    pydirectinput.keyDown("w")
                    time.sleep(0.30)
                    pydirectinput.keyUp("w")
                    time.sleep(0.08)
                    continue

                char_x = int(w_screen * 0.50)
                char_y = int(h_screen * 0.68)
                dx = tx - char_x
                dy = ty - char_y
                dist = (dx**2 + dy**2) ** 0.5

                self.log(f"-> Thấy Mũi Tên Ô Xanh tại ({tx:4d}, {ty:4d}) | Lệch ngang dx={dx:3d}, dy={dy:3d} (score={score:.2f})")

                # ĐIỀU KIỆN ĐÃ VÀO Ô: Chân nhân vật đã chạm tâm ô
                if dist < 45 or (abs(dx) <= 25 and -35 <= dy <= 20):
                    self.release_movement_keys()
                    self.log("[OK] ĐÃ BƯỚC VÀO TRONG TÂM Ô XANH! Mở ải thành công.")
                    time.sleep(0.5)
                    return True

                # ĐIỀU KHIỂN HƯỚNG BẰNG W, A, D (KHÔNG XOAY CHUỘT)
                keys_to_press = []
                if dy < -20:
                    keys_to_press.append("w")
                elif dy > 25:
                    keys_to_press.append("s")

                if dx < -25:
                    keys_to_press.append("a")
                elif dx > 25:
                    keys_to_press.append("d")

                if not keys_to_press:
                    keys_to_press = ["w"]

                pulse_time = 0.25 if dist > 100 else 0.15
                lbl_keys = "+".join(k.upper() for k in keys_to_press)
                self.log(f"   -> Bấm [{lbl_keys}] trong {pulse_time:.2f}s...")

                for k in keys_to_press:
                    pydirectinput.keyDown(k)
                time.sleep(pulse_time)
                for k in keys_to_press:
                    pydirectinput.keyUp(k)
                time.sleep(0.05)

            self.log("-> Kết thúc thời gian dò mũi tên.")
            return False
        finally:
            self.release_movement_keys()

    def navigate_to_green_zone(self, max_seconds=6.0):
        return self.walk_into_portal(max_seconds=max_seconds)

    def capture_screen(self, bbox=(0, 0, 1366, 768)):
        try:
            self.force_foreground()
            img = ImageGrab.grab(bbox=bbox)
            return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        except Exception:
            return None

    def find_template(self, tpl_name, bbox=(0, 0, 1366, 768), threshold=0.68):
        if tpl_name not in self.templates:
            return False, 0, 0, 0.0

        screen = self.capture_screen(bbox=bbox)
        if screen is None:
            return False, 0, 0, 0.0

        tpl = self.templates[tpl_name]
        if screen.shape[0] < tpl.shape[0] or screen.shape[1] < tpl.shape[1]:
            return False, 0, 0, 0.0

        res = cv2.matchTemplate(screen, tpl, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

        if max_val >= threshold:
            cx = bbox[0] + max_loc[0] + tpl.shape[1] // 2
            cy = bbox[1] + max_loc[1] + tpl.shape[0] // 2
            return True, cx, cy, float(max_val)
        return False, 0, 0, float(max_val)

    def find_template_multiscale(self, tpl_name, bbox=(0, 0, 1366, 768), threshold=0.68, scales=None):
        """Tìm template đa tỷ lệ (tự co giãn 0.60x -> 1.20x để khớp chuẩn mọi mức DPI/độ phân giải cửa hàng)."""
        if tpl_name not in self.templates:
            return False, 0, 0, 0.0, 1.0

        screen = self.capture_screen(bbox=bbox)
        if screen is None:
            return False, 0, 0, 0.0, 1.0

        tpl_orig = self.templates[tpl_name]
        if scales is None:
            scales = [round(0.60 + 0.04 * i, 2) for i in range(16)]  # 0.60 -> 1.20

        best_val = -1.0
        best_cx, best_cy = 0, 0
        best_scale = 1.0
        sh, sw = screen.shape[:2]

        for sc in scales:
            tw = max(8, int(tpl_orig.shape[1] * sc))
            th = max(8, int(tpl_orig.shape[0] * sc))
            if th >= sh or tw >= sw:
                continue
            tpl_s = tpl_orig if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_orig, (tw, th), interpolation=cv2.INTER_AREA if sc < 1.0 else cv2.INTER_CUBIC)
            res = cv2.matchTemplate(screen, tpl_s, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(res)
            if max_val > best_val:
                best_val = float(max_val)
                best_cx = bbox[0] + max_loc[0] + tw // 2
                best_cy = bbox[1] + max_loc[1] + th // 2
                best_scale = sc

        if best_val >= threshold:
            return True, best_cx, best_cy, best_val, best_scale
        return False, 0, 0, max(0.0, best_val), best_scale

    # --------------------------------------------------------------------------
    # QUÉT POPUP QUẢNG CÁO / THÔNG BÁO Ở SẢNH & TẮT BẰNG DẤU [X]
    # --------------------------------------------------------------------------
    def get_screen_pixel_rgb(self, x, y):
        hdc = 0
        try:
            hdc = win32gui.GetDC(0)
            color = win32gui.GetPixel(hdc, int(x), int(y))
            if color == -1:
                return (0, 0, 0)
            return (color & 0xFF, (color >> 8) & 0xFF, (color >> 16) & 0xFF)
        except Exception:
            return (0, 0, 0)
        finally:
            if hdc:
                try:
                    win32gui.ReleaseDC(0, hdc)
                except Exception:
                    pass

    @staticmethod
    def is_color_close(rgb1, rgb2, tolerance=25):
        return (
            abs(rgb1[0] - rgb2[0]) <= tolerance
            and abs(rgb1[1] - rgb2[1]) <= tolerance
            and abs(rgb1[2] - rgb2[2]) <= tolerance
        )

    def is_so_tay_truong_thanh_open(self, threshold=0.68):
        """Nhận diện bảng [Sổ Tay Trưởng Thành] che Sảnh bằng White-Mask."""
        return self._match_white_mask_template("so_tay_truong_thanh", (230, 65, 620, 185), threshold=threshold)

    def _close_so_tay_truong_thanh(self):
        """Đóng bảng [Sổ Tay Trưởng Thành]: bấm ESC trước rồi tap nhẹ nút [X] (1227, 156)."""
        self.press_esc(delay=0.7)
        self.click(1227, 156, delay=0.5, move_wait=0.20, label="Tắt Sổ Tay Trưởng Thành (X)")

    def check_and_close_popups(self, max_passes=2):
        """Quét các tọa độ dấu [X] popup 2 lần liên tiếp ngay sau khi vào game thành công."""
        self.check_hotkeys()
        self.force_foreground()
        popup_targets = [
            ("btn_close_popup", [(235, 235, 236), (255, 255, 255), (200, 200, 200)]),
            ("btn_close_x_nho", [(235, 235, 236), (255, 255, 255), (200, 200, 200)]),
        ]
        closed_any = False
        for scan_idx in range(1, max_passes + 1):
            self.log(f"-> Quét Popup Sảnh lần {scan_idx}/{max_passes}...")
            closed_this_pass = False

            ok_book, sc_book = self.is_so_tay_truong_thanh_open(threshold=0.68)
            if ok_book:
                self.so_tay_detected_during_exit = True
                self.log(f"[Popup Sảnh] Phát hiện [Sổ Tay Trưởng Thành] (score={sc_book:.2f}) -> Bấm [ESC] & tap [X] (1227, 156)!")
                self._close_so_tay_truong_thanh()
                closed_any = True
                closed_this_pass = True
                continue

            for btn_name, target_colors in popup_targets:
                if btn_name not in COORDS:
                    continue
                px, py = COORDS[btn_name]
                current_rgb = self.get_screen_pixel_rgb(px, py)
                if any(self.is_color_close(current_rgb, t_rgb, tolerance=25) for t_rgb in target_colors):
                    self.log(f"[Popup Sảnh] Phát hiện dấu [X] tại [{btn_name}] ({px}, {py}) RGB={current_rgb} -> Bấm tắt!")
                    self.click(px, py, delay=0.9, move_wait=0.25, label=f"Tắt Popup {btn_name}", clicks=1)
                    closed_any = True
                    closed_this_pass = True
                    break
            if not closed_this_pass and scan_idx < max_passes:
                time.sleep(0.4)
        return closed_any

    # --------------------------------------------------------------------------
    # CUỘN DANH SÁCH NHÂN VẬT (CHỈ DÙNG CHO CÁC SLOT ĐÁY >= 8)
    # --------------------------------------------------------------------------
    def scroll_char_list_to_bottom(self):
        # BỎ HOÀN TOÀN CUỘN CHUỘT THEO YÊU CẦU: Giữ nguyên vị trí cố định để tránh lệch tọa độ
        self.log("-> [Bỏ Cuộn Chuột] Giữ nguyên vị trí danh sách nhân vật cố định.")
        return

    # --------------------------------------------------------------------------
    # MỞ MENU & CHỌN NHÂN VẬT
    # --------------------------------------------------------------------------
    def is_char_select_open(self, threshold=0.72):
        """Nhận diện màn hình Chọn Nhân Vật qua tiêu đề [LIST NHÂN VẬT] và nút [VÀO GAME]."""
        checks = [
            ("header_list_nv", (0, 15, 340, 125)),
            ("btn_vao_game_tpl", (940, 500, 1260, 665)),
        ]
        for tpl_name, bbox in checks:
            tpl = self.templates.get(tpl_name)
            if tpl is None:
                continue
            screen = self.capture_screen(bbox)
            if screen is None or screen.size == 0:
                continue
            scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
            tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
            sh, sw = scr_gray.shape[:2]
            th, tw = tpl_gray.shape[:2]
            best = 0.0
            for sc in (0.90, 0.95, 1.00, 1.05, 1.10):
                nw = max(10, int(tw * sc))
                nh = max(8, int(th * sc))
                if nw >= sw or nh >= sh:
                    continue
                rt = tpl_gray if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_gray, (nw, nh))
                res = cv2.matchTemplate(scr_gray, rt, cv2.TM_CCOEFF_NORMED)
                _, mx, _, _ = cv2.minMaxLoc(res)
                if mx > best:
                    best = float(mx)
            if best >= (max(threshold, 0.78) if tpl_name == "rank_to_cao" else threshold):
                return True, best, tpl_name
        return False, 0.0, ""

    def wait_for_char_select_open(self, timeout=10.0, stable_hits=2, post_buffer=1.8):
        """
        Chờ màn hình Chọn Nhân Vật (LIST NHÂN VẬT / VÀO GAME) hiện ổn định liên tục `stable_hits` nhịp,
        sau đó đợi thêm `post_buffer` để cột danh sách nhân vật bên trái tải hoàn chỉnh & nhận chuột 100%.
        """
        t0 = time.time()
        hits = 0
        while time.time() - t0 < timeout:
            self.check_hotkeys()
            self.force_foreground()
            found, score, matched = self.is_char_select_open(threshold=0.72)
            if found:
                hits += 1
                if hits >= stable_hits:
                    elapsed = time.time() - t0
                    self.log(f"-> [OK] Mắt Thần xác nhận màn [LIST NHÂN VẬT] sau {elapsed:.1f}s ({matched}, score={score:.2f})! Chờ thêm {post_buffer:.1f}s ổn định danh sách...")
                    self._sleep_hotkeys(post_buffer)
                    return True
            else:
                hits = 0
            self._sleep_hotkeys(0.4)
        return False

    def open_char_select_from_lobby(self):
        self.force_foreground()
        for attempt in range(1, 4):
            self.check_hotkeys()
            if self.is_char_select_open()[0]:
                self._sleep_hotkeys(1.2)
                return True
            if attempt > 1:
                self.log(f"-> [Thử lại {attempt}/3] Mở lại Menu Sảnh vào [LIST NHÂN VẬT]...")
            if not self.is_lobby_loaded(threshold=0.60)[0] and not self.is_esc_menu_open(threshold=0.62)[0]:
                if not self.check_and_close_popups(max_passes=1):
                    self.press_esc(delay=0.9)
            self.click_coord("btn_menu", delay=1.0, move_wait=0.20)
            if not self.is_esc_menu_open(threshold=0.62)[0]:
                self.press_esc(delay=1.2)
            if not self.is_esc_menu_open(threshold=0.62)[0]:
                self.press_esc(delay=1.2)
            self.click_coord("btn_cai_dat_gear", delay=1.0, move_wait=0.20)
            self.click_coord("btn_doi_nhan_vat", delay=0.8, move_wait=0.24)
            if self.wait_for_char_select_open(timeout=10.0, stable_hits=2, post_buffer=1.8):
                return True
        return False

    def open_char_select_from_dungeon(self, use_char_select_detect=False):
        if not use_char_select_detect:
            self.force_foreground()
            self.press_esc(delay=2.0)
            self.log("-> Đợi thêm 1.0s ổn định bảng Menu...")
            time.sleep(1.0)
            self.click_coord("btn_cai_dat_gear", delay=1.8, move_wait=0.25)
            self.click_coord("btn_doi_nhan_vat", delay=4.8, move_wait=0.24)
            return True

        for attempt in range(1, 4):
            self.check_hotkeys()
            self.force_foreground()
            if self.is_char_select_open()[0]:
                return True
            if attempt > 1:
                self.log(f"-> [Thử lại {attempt}/3] Chưa thấy màn [LIST NHÂN VẬT] -> Bấm thoát lại...")
            self.press_esc(delay=1.6)
            self._sleep_hotkeys(0.7)
            self.click_coord("btn_cai_dat_gear", delay=1.5, move_wait=0.25)
            self.click_coord("btn_doi_nhan_vat", delay=1.0, move_wait=0.24)
            if self.wait_for_char_select_open(timeout=8.0, post_buffer=0.5):
                return True
        self.log("[!] Không thấy màn [LIST NHÂN VẬT] sau 3 lần thử -> Tiếp tục thao tác dự phòng...")
        return False

    # --------------------------------------------------------------------------
    # CƠ CHẾ ĐỔI NHÂN VẬT CHUẨN XÁC (HỖ TRỢ >= 11 NV VÀ < 11 NV, KHÔNG CUỘN CHUỘT)
    # --------------------------------------------------------------------------
    def _resolve_slot_coord_key(self, slot_num, total_chars, is_direct_test=False):
        """
        Quy đổi (slot_num, total_chars) -> (coord_key, description) không cuộn chuột:
        - >= 11 NV: Slot 1 -> slot_1; Slot 2..7 -> slot_2 (thay thế); Slot 8..12 -> slot_8..slot_12.
        - 6..10 NV: Slot 1 -> slot_1; Slot 2..(total-4) -> slot_2 (thay thế);
                    4 slot cuối (total-3..total) -> slot_8..slot_11.
        - <= 5 NV : Bấm trực tiếp slot_1..slot_5.
        """
        if is_direct_test:
            coord_key = f"slot_{slot_num}" if f"slot_{slot_num}" in COORDS else f"slot_{min(6, max(1, slot_num))}"
            x, y = COORDS[coord_key]
            return coord_key, f"Test Trực Tiếp: Bấm ô {coord_key} ({x}, {y}) [CỐ ĐỊNH, KHÔNG CUỘN]"

        if total_chars >= 11:
            if slot_num == 1:
                return "slot_1", f"Slot 1/{total_chars}: Bấm đầu danh sách (CỐ ĐỊNH, KHÔNG CUỘN)"
            if 2 <= slot_num <= 7:
                return "slot_2", f"Slot {slot_num}/{total_chars}: Thay thế vị trí -> Bấm slot_2 (KHÔNG CUỘN)"
            idx = max(8, min(12, slot_num))
            coord_key = f"slot_{idx}"
            return coord_key, f"Slot {slot_num}/{total_chars}: Vị trí cố định -> Bấm {coord_key} (KHÔNG CUỘN)"

        if total_chars >= 6:
            if slot_num == 1:
                return "slot_1", f"Slot 1/{total_chars}: Bấm đầu danh sách (CỐ ĐỊNH, KHÔNG CUỘN)"
            bottom_start = total_chars - 3
            if slot_num < bottom_start:
                return "slot_2", f"Slot {slot_num}/{total_chars} (Acc < 11, nhóm thay thế 2..{bottom_start - 1}): Bấm slot_2 (KHÔNG CUỘN)"
            mapped_idx = max(8, min(11, 8 + (slot_num - bottom_start)))
            coord_key = f"slot_{mapped_idx}"
            return coord_key, f"Slot {slot_num}/{total_chars} (Acc < 11): Ánh xạ cố định -> Bấm {coord_key} (KHÔNG CUỘN)"

        safe_slot = max(1, min(6, slot_num))
        coord_key = f"slot_{safe_slot}"
        return coord_key, f"Slot {slot_num}/{total_chars}: Bấm trực tiếp {coord_key} (KHÔNG CUỘN)"

    @staticmethod
    def _to_white_mask(bgr):
        b, g, r = cv2.split(bgr)
        return ((r > 205) & (g > 205) & (b > 205)).astype(np.uint8) * 255

    def is_lobby_loaded(self, threshold=0.62):
        """
        Nhận diện đã tải vào Sảnh Chính bằng kỹ thuật lọc nét trắng (White-Mask)
        cho 2 icon cố định: Cửa Hàng & Hai Kiếm Chéo (không phụ thuộc nền 3D hay chấm đỏ '!').
        """
        checks = [
            ("lobby_icon_shop", (1100, 40, 1205, 130)),
            ("lobby_icon_sword", (1245, 265, 1355, 375)),
        ]
        matched_count = 0
        best_scores = []
        for tpl_name, bbox in checks:
            tpl = self.templates.get(tpl_name)
            if tpl is None:
                continue
            screen = self.capture_screen(bbox)
            if screen is None or screen.size == 0:
                continue
            sub_m = self._to_white_mask(screen)
            tpl_m = self._to_white_mask(tpl)
            if np.count_nonzero(tpl_m) < 40 or np.count_nonzero(sub_m) < 40:
                best_scores.append(0.0)
                continue
            best = 0.0
            sh, sw = sub_m.shape[:2]
            th, tw = tpl_m.shape[:2]
            for sc in (0.95, 1.00, 1.05):
                nw = max(10, int(tw * sc))
                nh = max(10, int(th * sc))
                if nw >= sw or nh >= sh:
                    continue
                rt = tpl_m if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_m, (nw, nh))
                res = cv2.matchTemplate(sub_m, rt, cv2.TM_CCOEFF_NORMED)
                _, mx, _, _ = cv2.minMaxLoc(res)
                if mx > best:
                    best = float(mx)
            best_scores.append(best)
            if best >= threshold:
                matched_count += 1
        # Chỉ cần 1 trong 2 icon đạt >= threshold (hoặc cả 2) là xác nhận Sảnh Chính đã tải xong
        top_score = max(best_scores) if best_scores else 0.0
        return (matched_count >= 1), top_score

    def wait_for_lobby_loaded(self, min_wait=2.5, timeout=25.0, stable_hits=2, post_buffer=0.8):
        """
        Chờ Sảnh Chính tải xong 100% bằng Mắt Thần (tối thiểu `min_wait`, tối đa `timeout`).
        - Khi phát hiện icon Sảnh rõ liên tục `stable_hits` nhịp (mỗi nhịp 0.5s) -> chờ thêm `post_buffer` rồi chạy tiếp ngay!
        - Nếu hết `timeout` mà chưa thấy -> tiếp tục an toàn.
        """
        self.log(f"-> [Mắt Thần Sảnh] Chờ chuyển cảnh {min_wait:.1f}s rồi quét icon Sảnh (tự tắt Popup nếu bị che, tối đa {timeout:.0f}s)...")
        t_start = time.time()
        self._sleep_hotkeys(min_wait)
        hits = 0
        last_popup_check = 0.0
        while time.time() - t_start < timeout:
            self.check_hotkeys()
            self.force_foreground()
            loaded, score = self.is_lobby_loaded(threshold=0.62)
            if loaded:
                hits += 1
                if hits >= stable_hits:
                    elapsed = time.time() - t_start
                    self.log(f"-> [OK] Mắt Thần xác nhận đã vào Sảnh Chính sau {elapsed:.1f}s (score={score:.2f})! Ổn định thêm {post_buffer:.1f}s...")
                    self._sleep_hotkeys(post_buffer)
                    return True
            else:
                hits = 0
                elapsed_now = time.time() - t_start
                # Nếu đã qua 4.5s mà vẫn chưa thấy Sảnh -> kiểm tra & tắt Popup che màn hình ngay (mỗi 2.0s)
                if elapsed_now >= 4.5 and (elapsed_now - last_popup_check) >= 2.0:
                    last_popup_check = elapsed_now
                    if self.check_and_close_popups(max_passes=1):
                        self.log("-> [Mắt Thần Sảnh] Đã tắt Popup che Sảnh -> Tiếp tục quét icon Sảnh...")
                        continue
            self._sleep_hotkeys(0.5)
        self.log(f"[!] Hết {timeout:.0f}s quét Sảnh Chính -> Tiếp tục thao tác...")
        return False

    def switch_to_slot(self, slot_num, total_chars=12, from_screen="lobby", is_direct_test=False, use_lobby_detect=True):
        mode_tag = " [MẮT THẦN SẢNH]" if use_lobby_detect else ""
        self.log(f"\n=== [ĐỔI NHÂN VẬT: SLOT {slot_num}/{total_chars}{mode_tag}] ===")

        if from_screen == "lobby":
            if not self.open_char_select_from_lobby() and not self.is_char_select_open()[0]:
                self.log("[!] Chưa mở được [LIST NHÂN VẬT] (nghi bị Popup che) -> Quét tắt Popup & thử mở lại...")
                self.check_and_close_popups(max_passes=2)
                if not self.open_char_select_from_lobby() and not self.is_char_select_open()[0]:
                    raise RuntimeError(f"Không thể mở màn Chọn Nhân Vật để chuyển sang Slot {slot_num} (tránh chạy trùng nhân vật cũ)!")
        elif from_screen == "dungeon":
            self.open_char_select_from_dungeon()
        else:
            self.log("-> Đang ở sẵn màn hình Chọn Nhân Vật.")

        coord_key, desc = self._resolve_slot_coord_key(slot_num, total_chars, is_direct_test=is_direct_test)
        x, y = COORDS[coord_key]

        self.log(f"-> Thao tác: {desc}")
        self.log("-> Giữ nguyên danh sách nhân vật cố định, TUYỆT ĐỐI KHÔNG CUỘN CHUỘT!")

        # Bấm chọn ô nhân vật ĐÚNG 1 LẦN (bấm 2 lần trên slot_2 thay thế sẽ bị nhảy cóc sang slot kế tiếp!)
        self.click(x, y, delay=1.6, move_wait=0.28, label=f"Chọn Slot {slot_num}")

        # Bấm [VÀO GAME]
        self.click_coord("btn_vao_game", delay=0.5, move_wait=0.25, clicks=2)
        if use_lobby_detect:
            self.wait_for_lobby_loaded(min_wait=2.5, timeout=25.0, stable_hits=2, post_buffer=0.8)
        else:
            self.log(f"[OK] Đã chọn và đang tải vào nhân vật Slot {slot_num} (chờ cố định 13.5s ổn định sảnh)...")
            self._sleep_hotkeys(13.5)
        self.force_foreground()
        self.press_key('space', hold=0.10, delay=0.40)
        self.check_and_close_popups()

    def return_to_slot_1(self, from_screen="lobby", drag_count=3):
        """
        Đang ở bất kỳ slot nào: Mở màn Chọn Nhân Vật -> nắm giữ chuột kéo xuống (cuộn danh sách lên đầu)
        -> đợi 2.0s ổn định -> bấm tọa độ slot_char_1 (181, 167) -> bấm [VÀO GAME] vào Sảnh Slot 1.
        """
        self.log("\n=== [QUAY VỀ SLOT 1 (KÉO DANH SÁCH LÊN ĐẦU)] ===")

        if from_screen == "lobby":
            self.open_char_select_from_lobby()
        elif from_screen == "dungeon":
            self.open_char_select_from_dungeon()
        else:
            self.log("-> Đang ở sẵn màn hình Chọn Nhân Vật.")

        # Nắm giữ chuột trái kéo xuống trên cột danh sách nhân vật để đẩy danh sách lên trên cùng
        for i in range(1, drag_count + 1):
            self.check_hotkeys()
            self.mouse_drag(
                185, 190, 185, 690,
                steps=18,
                step_delay=0.015,
                post_wait=0.35,
                label=f"Kéo danh sách NV xuống -> lên đầu ({i}/{drag_count})"
            )

        self.log("-> Đợi 1.2s ổn định danh sách nhân vật...")
        self.check_hotkeys()
        self._sleep_hotkeys(1.2)

        # Bấm chọn Slot 1 chuẩn theo tọa độ slot_char_1 (181, 167)
        x, y = COORDS["slot_char_1"]
        self.click(x, y, delay=1.6, move_wait=0.28, label="Chọn Slot 1 (slot_char_1)")

        # Bấm [VÀO GAME] vào Sảnh cho Slot 1 (dùng Mắt Thần Sảnh)
        self.click_coord("btn_vao_game", delay=0.5, move_wait=0.25, clicks=2)
        self.wait_for_lobby_loaded(min_wait=2.5, timeout=25.0, stable_hits=2, post_buffer=0.8)
        self.force_foreground()
        self.press_key('space', hold=0.10, delay=0.40)
        self.check_and_close_popups()

    def classify_exit_popup(self):
        """
        Phân biệt 2 loại bảng [GỢI Ý] khi thoát ải:
        - 'warn': Đang trong ải Boss chưa chết (3 dòng: '...sẽ mất thưởng đã rơi') -> TUYỆT ĐỐI bấm HỦY (475, 505)!
        - 'safe': Đã xong ải (1 dòng: 'Xác nhận kết thúc thám hiểm chứ?') -> An toàn bấm XÁC NHẬN (880, 505)!
        - 'none': Không thấy bảng GỢI Ý.
        """
        # Quét khung rộng (420, 300 -> 960, 470) để bù hoàn toàn chênh lệch thanh tiêu đề Windows;
        # Bỏ đếm pixel vùng dòng 2-3 để tuyệt đối không nhận nhầm bảng an toàn thành cảnh báo!
        wide_bbox = (420, 300, 960, 470)
        ok_warn, s_warn = self._match_white_mask_template("popup_exit_warn", wide_bbox, threshold=0.70)
        ok_safe, s_safe = self._match_white_mask_template("popup_exit_safe", wide_bbox, threshold=0.62)
        if ok_warn and s_warn > s_safe + 0.08:
            return "warn", s_warn
        if ok_safe:
            return "safe", s_safe
        return "none", max(s_warn, s_safe)

    def is_revive_popup_open(self, threshold=0.62):
        """Nhận diện nút [HỒI SINH TẠI CHỖ] khi nhân vật bị Boss đánh bại (Grayscale >= 0.72 hoặc White-Mask >= 0.56)."""
        tpl = self.templates.get("btn_hoi_sinh_tai_cho")
        if tpl is None:
            return False, 912, 585, 0.0
        bbox = (760, 520, 1060, 645)
        screen = self.capture_screen(bbox)
        if screen is None or screen.size == 0:
            return False, 912, 585, 0.0
        scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
        sub_m = self._to_white_mask(screen)
        tpl_m = self._to_white_mask(tpl)
        best = 0.0
        best_cx, best_cy = 912, 585
        sh, sw = scr_gray.shape[:2]
        th, tw = tpl_gray.shape[:2]
        for sc in (0.95, 1.00, 1.05):
            nw = max(8, int(tw * sc))
            nh = max(8, int(th * sc))
            if nw >= sw or nh >= sh:
                continue
            rg = tpl_gray if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_gray, (nw, nh))
            _, g_mx, _, g_loc = cv2.minMaxLoc(cv2.matchTemplate(scr_gray, rg, cv2.TM_CCOEFF_NORMED))
            if g_mx >= 0.72 and g_mx > best:
                best = float(g_mx)
                best_cx = bbox[0] + g_loc[0] + nw // 2
                best_cy = bbox[1] + g_loc[1] + nh // 2
            if np.count_nonzero(tpl_m) >= 25 and np.count_nonzero(sub_m) >= 25:
                rm = tpl_m if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_m, (nw, nh))
                _, w_mx, _, w_loc = cv2.minMaxLoc(cv2.matchTemplate(sub_m, rm, cv2.TM_CCOEFF_NORMED))
                if w_mx >= 0.56 and w_mx > best:
                    best = float(w_mx)
                    best_cx = bbox[0] + w_loc[0] + nw // 2
                    best_cy = bbox[1] + w_loc[1] + nh // 2
        return (best > 0.0), best_cx, best_cy, best

    def _safe_exit_via_door_icon(self):
        """
        Thoát dự phòng bằng Icon Cửa Thoát Ải (765, 72) kèm kiểm tra phân biệt 2 bảng GỢI Ý:
        - Nếu hiện bảng cảnh báo mất thưởng ('warn') -> bấm HỦY (475, 525) và trả về False (chưa thoát).
        - Nếu hiện bảng an toàn ('safe') hoặc không cảnh báo -> bấm XÁC NHẬN (880, 525) -> Mắt Thần Sảnh -> trả về True.
        """
        self.click_coord("btn_cua_thoat_ai", delay=1.2, move_wait=0.25)
        popup_kind, p_score = self.classify_exit_popup()
        if popup_kind == "warn":
            self.log(f"-> [CHỐNG THOÁT NON] Phát hiện cảnh báo 'sẽ mất thưởng đã rơi' (score={p_score:.2f}) -> Bấm HỦY (475, 525) ở lại ải!")
            self.click(475, 525, delay=0.8, move_wait=0.22, label="Hủy thoát non")
            return False
        self.log(f"-> [OK] Bảng xác nhận thoát an toàn ({popup_kind}, score={p_score:.2f}) -> Bấm XÁC NHẬN (880, 525)!")
        self.click_coord("btn_xac_nhan_thoat_ai", delay=0.8, move_wait=0.25)
        self.wait_for_lobby_loaded(min_wait=2.5, timeout=25.0, stable_hits=2, post_buffer=0.8)
        return True

    def is_esc_menu_open(self, threshold=0.62):
        """
        Nhận diện bảng Menu (khi bấm ESC trong ải hoặc ngoài Sảnh) bằng so khớp Grayscale đa tỷ lệ
        (giống LỐI CHƠI / Bảng Thưởng — cực kỳ ổn định, không bị vỡ nét như nhị phân White-Mask).
        """
        checks = [
            ("esc_menu_trang_bi", (960, 70, 1280, 225), "TRANG BỊ"),
            ("esc_menu_ky_nang", (960, 170, 1280, 325), "KỸ NĂNG"),
        ]
        best_overall = 0.0
        for tpl_name, bbox, label in checks:
            tpl = self.templates.get(tpl_name)
            if tpl is None:
                continue
            screen = self.capture_screen(bbox)
            if screen is None or screen.size == 0:
                continue
            scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
            tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
            sh, sw = scr_gray.shape[:2]
            th, tw = tpl_gray.shape[:2]
            best = 0.0
            for sc in (0.90, 0.95, 1.00, 1.05, 1.10):
                nw = max(10, int(tw * sc))
                nh = max(8, int(th * sc))
                if nw >= sw or nh >= sh:
                    continue
                rt = tpl_gray if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_gray, (nw, nh))
                res = cv2.matchTemplate(scr_gray, rt, cv2.TM_CCOEFF_NORMED)
                _, mx, _, _ = cv2.minMaxLoc(res)
                if mx > best:
                    best = float(mx)
            if best > best_overall:
                best_overall = best
            if best >= threshold:
                return True, best, label
        return False, best_overall, ""

    def _exit_if_crystal_pillar_open(self, threshold=0.76):
        """Nếu nhân vật bị hút vào Cột Thủy Tinh (hiện 3 lựa chọn), bấm [C] Thoát Phó Bản về Sảnh; nếu vẫn còn trong ải thì trả về False để thoát bằng Cửa."""
        ok_crys, sc_crys = self.is_crystal_pillar_open(threshold=threshold)
        if not ok_crys:
            return False
        self.log(f"-> [Mắt Thần Cột Thủy Tinh] Đang mở 3 lựa chọn (score={sc_crys:.2f}) -> Bấm [C] (Thoát Phó Bản) về Sảnh!")
        self.press_key("c", hold=0.15, delay=1.5)
        if self.is_dungeon_hud_open(threshold=0.62)[0]:
            self.log("-> [Cảnh báo] Bấm [C] nhưng vẫn còn HUD trong ải -> Chuyển sang thoát bằng Icon Cửa Thoát Ải!")
            return False
        self.wait_for_lobby_loaded(min_wait=2.5, timeout=25.0, stable_hits=2, post_buffer=0.8)
        if self.is_dungeon_hud_open(threshold=0.62)[0]:
            self.log("-> [Cảnh báo] Hết 25s vẫn còn trong ải -> Thoát lại bằng Icon Cửa Thoát Ải!")
            return False
        self.force_foreground()
        self.press_key('space', hold=0.10, delay=0.40)
        self.check_and_close_popups()
        return True

    def reload_current_char_to_lobby(self, use_smart_vision=True):
        """
        Thoát ải về Sảnh Chính (chỉ chạy SAU KHI đã thấy & tắt xong bảng phần thưởng):
        - Khi bật `use_smart_vision`: Thoát trực tiếp bằng Icon Cửa Thoát Ải (765, 72) -> XÁC NHẬN (880, 525) -> Mắt Thần Sảnh.
          (Bỏ hẳn ESC & Bánh răng trong ải -> nhanh hơn ~10s/lượt và tuyệt đối không bấm nhầm Đánh Thường!)
        """
        if not use_smart_vision:
            self.log("\n-> Thoát về sảnh: Bấm [VÀO GAME] ngay nhân vật đang đứng sẵn (BỎ CHỌN SLOT)...")
            self.open_char_select_from_dungeon(use_char_select_detect=False)
            self.click_coord("btn_vao_game", delay=0.5, move_wait=0.25, clicks=2)
            self.log("[OK] Đã về lại Sảnh Chính (chờ cố định 13.5s ổn định sảnh)...")
            self._sleep_hotkeys(13.5)
            self.force_foreground()
            self.press_key('space', hold=0.10, delay=0.40)
            self.check_and_close_popups()
            return

        self.log("\n-> [Thoát Ải Trực Tiếp] Bấm Icon Cửa Thoát Ải (765, 72) -> XÁC NHẬN (880, 525) về Sảnh...")
        self.force_foreground()

        # Nếu game đã tự đưa về Sảnh Chính sau khi tắt bảng thưởng -> không cần bấm thoát nữa
        if self.is_lobby_loaded(threshold=0.62)[0]:
            self.log("-> [OK] Nhân vật đã ở sẵn ngoài Sảnh Chính!")
            self.press_key('space', hold=0.10, delay=0.40)
            self.check_and_close_popups()
            return

        if self._exit_if_crystal_pillar_open():
            return

        # Thử tối đa 2 lần bấm Icon Cửa Thoát Ải -> XÁC NHẬN (phòng trường hợp cú đầu bị lỡ do vừa tắt bảng thưởng)
        for exit_try in range(1, 3):
            self.check_hotkeys()
            if self.is_lobby_loaded(threshold=0.62)[0]:
                break
            if self._exit_if_crystal_pillar_open():
                return

            # Chờ tối đa 3.0s cho Icon Cửa Thoát Ải hiện rõ trên mép trên
            t_wait_door = time.time()
            while time.time() - t_wait_door < 3.0:
                self.check_hotkeys()
                if self._match_white_mask_template("dungeon_icon_exit", (725, 35, 815, 115), threshold=0.56)[0]:
                    break
                if self._exit_if_crystal_pillar_open():
                    return
                if self.is_lobby_loaded(threshold=0.62)[0]:
                    break
                self._sleep_hotkeys(0.3)

            if self.is_lobby_loaded(threshold=0.62)[0]:
                break

            if self.is_lobby_loaded(threshold=0.62)[0]:
                break

            if exit_try > 1:
                self.log("-> [Thử lại 2/2] Bấm lại Icon Cửa Thoát Ải (765, 72) -> XÁC NHẬN (880, 525)...")

            exited = self._safe_exit_via_door_icon()
            if not exited:
                # Bị cảnh báo mất thưởng ('warn') và đã bấm HỦY -> không bấm thoát thêm
                self.log("-> [Dừng thoát] Đã bấm HỦY cảnh báo mất thưởng để bảo vệ thưởng!")
                return

            if self.is_lobby_loaded(threshold=0.62)[0]:
                break

        self.force_foreground()
        self.press_key('space', hold=0.10, delay=0.40)
        self.check_and_close_popups()

    def exit_dungeon_to_lobby(self):
        """Alias tương thích."""
        return self.reload_current_char_to_lobby()

    # --------------------------------------------------------------------------
    # KIỂM TRA BẢNG GHÉP VÀ ĐẾM SỐ LƯỢNG NGƯỜI (DƯỚI 4 TỪ CHỐI, ĐỦ 4 VÀO NGAY)
    # --------------------------------------------------------------------------
    def is_match_popup_open(self, screen):
        """Kiểm tra bảng Chuẩn Bị Chiến Đấu đã nảy lên chưa bằng cách nhận diện nút [CHUẨN BỊ] màu xanh."""
        if screen is None:
            return False
        try:
            if screen.shape[1] != 1366 or screen.shape[0] != 768:
                screen = cv2.resize(screen, (1366, 768))
            # Vùng nút [CHUẨN BỊ] (x: 780..960, y: 580..650)
            btn_chuan_bi = screen[580:650, 780:960]
            b = btn_chuan_bi[:, :, 0]
            g = btn_chuan_bi[:, :, 1]
            r = btn_chuan_bi[:, :, 2]
            blue_count = np.count_nonzero((b > 170) & (b > r * 1.3) & (g > 70))
            return blue_count > 1500
        except Exception:
            return False

    def count_ready_players(self, screen):
        """
        Đếm số lượng thành viên trong bảng Chuẩn Bị Chiến Đấu:
        - Slot 1: Luôn là người chơi (1 người).
        - Slot 2, 3, 4: Quét dải màu xanh lá cây Sẵn Sàng (y: 320..450).
        Tự động chuẩn hóa kích thước về 1366x768 chuẩn xác 100%.
        """
        try:
            if screen.shape[1] != 1366 or screen.shape[0] != 768:
                screen = cv2.resize(screen, (1366, 768))

            crop = screen[320:450, 500:1050]
            hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
            green_mask = cv2.inRange(hsv, (35, 80, 80), (85, 255, 255))

            # Slot 2 (x: 570..690 -> trong crop: 70..190)
            s2 = np.count_nonzero(green_mask[:, 70:190]) >= 400
            # Slot 3 (x: 720..840 -> trong crop: 220..340)
            s3 = np.count_nonzero(green_mask[:, 220:340]) >= 400
            # Slot 4 (x: 870..990 -> trong crop: 370..490)
            s4 = np.count_nonzero(green_mask[:, 370:490]) >= 400

            total = 1 + (1 if s2 else 0) + (1 if s3 else 0) + (1 if s4 else 0)
            return total
        except Exception:
            return 1

    def _click_ready_and_verify(self):
        """Bấm [CHUẨN BỊ] (866, 615) và quét kiểm tra lại; nếu bảng Chuẩn Bị vẫn còn thì bấm bổ sung."""
        rx, ry = COORDS["btn_chuan_bi"]
        self.spam_click(rx, ry, count=5, interval=0.06, label="Spam Chuẩn Bị")
        time.sleep(0.25)
        self.click(rx, ry, delay=0.6, move_wait=0.22, label="Xác nhận Chuẩn Bị")
        screen_chk = self.capture_screen((0, 0, 1366, 768))
        if screen_chk is not None and self.is_match_popup_open(screen_chk):
            self.log("-> [Thử lại] Bảng Chuẩn Bị vẫn đang hiện -> Bấm bổ sung [CHUẨN BỊ] (866, 615)!")
            self.click(rx, ry, delay=0.8, move_wait=0.22, label="Bấm lại Chuẩn Bị")

    def _exit_match_lobby_safely(self, max_esc=4):
        """Thoát phòng chờ / menu sâu về Sảnh Chính an toàn: ESC từng bước (tối đa 4 lần), dừng ngay khi thấy Sảnh."""
        for _ in range(max_esc):
            self.check_hotkeys()
            if self.is_lobby_loaded(threshold=0.62)[0]:
                return True
            self.press_esc(delay=1.2)
            self.check_and_close_popups(max_passes=1)
            if self.is_lobby_loaded(threshold=0.62)[0]:
                return True
        return self.is_lobby_loaded(threshold=0.62)[0]

    def handle_ready_after_matchmaking(self, require_4_bots=True):
        """
        1. Chờ bảng "CHUẨN BỊ CHIẾN ĐẤU" xuất hiện (tối đa 11s, kiểm tra mỗi 0.25s).
        2. Nếu `require_4_bots=False` (Chinh Phạt/Ngục chế độ vào nhanh): đợi 0.3s ổn định rồi bấm [CHUẨN BỊ]!
        3. Nếu `require_4_bots=True` (Lọc 4 Bot): đếm người sẵn sàng -> đủ 4 vào ngay, dưới 4 bấm [TỪ CHỐI] chờ 6.0s ghép lại.
        """
        self.log("-> Đang chờ bảng ghép [Chuẩn Bị Chiến Đấu] xuất hiện...")
        popup_found = False
        start_time = time.time()

        # Vòng lặp chờ bảng nảy lên tối đa 11s
        while time.time() - start_time < 11.0:
            self.check_hotkeys()
            screen = self.capture_screen((0, 0, 1366, 768))
            if self.is_match_popup_open(screen):
                popup_found = True
                self.log(f"-> [OK] Bảng Chuẩn Bị đã xuất hiện sau {time.time() - start_time:.1f}s!")
                break
            time.sleep(0.25)

        if not popup_found:
            self.log("[!] Hết 11s chưa thấy bảng Chuẩn Bị xuất hiện (đang tìm trận hoặc bị lag).")
            return False

        if not require_4_bots:
            time.sleep(0.30)
            self.log("-> [VÀO TRẬN NGAY - KHÔNG TỪ CHỐI] Spam click [CHUẨN BỊ] (866, 615)...")
            self._click_ready_and_verify()
            return True

        # Cho thêm 0.3s để các thẻ Bot ổn định
        time.sleep(0.3)
        screen = self.capture_screen((0, 0, 1366, 768))
        total_players = self.count_ready_players(screen)
        self.log(f"-> Quét số lượng người trong phòng: {total_players}/4 thành viên")

        # Nếu chưa đủ 4, chờ thêm 0.45s quét lại lần 2 tránh trường hợp thẻ tải chậm
        if total_players < 4:
            time.sleep(0.45)
            screen2 = self.capture_screen((0, 0, 1366, 768))
            if screen2 is not None:
                total_players = self.count_ready_players(screen2)
                self.log(f"-> Quét lại lần 2: {total_players}/4 thành viên (đã trừ hao tải chậm)")

        # TRƯỜNG HỢP 1: DƯỚI 4 NGƯỜI -> BẤM TỪ CHỐI VÀ ĐỢI 6.0S ĐỂ GHÉP LẠI!
        if total_players < 4:
            self.log(f"-> [THIẾU NGƯỜI: Chỉ có {total_players}/4] Bấm [TỪ CHỐI] (537, 620) và đợi 6.0s rồi ghép lại...")
            self.click(COORDS["btn_tu_choi"][0], COORDS["btn_tu_choi"][1], delay=0.4, move_wait=0.28, label="Bấm Từ Chối")
            t_decline_wait = time.time()
            while time.time() - t_decline_wait < 5.6:
                self.check_hotkeys()
                time.sleep(0.2)
            return False

        # TRƯỜNG HỢP 2: ĐỦ 4 NGƯỜI (1 NGƯỜI + 3 BOT HOÀN HẢO) -> BẤM CHUẨN BỊ NGAY!
        self.log("-> [ĐỦ 4 NGƯỜI - 3 BOT SẴN SÀNG] Spam click [CHUẨN BỊ] (866, 615) vào trận ngay!")
        self._click_ready_and_verify()
        return True

    def _matchmake_stage_with_reset(self, stage_name, open_team_fn, match_btn="btn_ghep_cap_nhanh", max_cycles=4, max_declines=3, require_4_bots=True):
        """
        Ghép cặp vào ải với cơ chế chống văng:
        - `require_4_bots=True`: Lọc 4 Bot (dưới 4 người bấm Từ Chối, quá 3 lần thoát ra vào lại).
        - `require_4_bots=False`: Vào trận ngay không từ chối (tối ưu tốc độ khi đã có Mắt Thần).
        """
        for cycle in range(1, max_cycles + 1):
            self.check_hotkeys()
            if cycle > 1:
                self.log(f"\n-> [Vào lại {stage_name} - Vòng {cycle}/{max_cycles}] Thao tác vào ải lại như bình thường...")

            open_team_fn()

            for attempt in range(1, max_declines + 1):
                self.check_hotkeys()
                if attempt > 1:
                    self.log(f"-> [Ghép lại lần {attempt}/{max_declines}] Bấm [Ghép Cặp Nhanh]...")
                self.click_coord(match_btn, delay=0.7, move_wait=0.22)

                if self.handle_ready_after_matchmaking(require_4_bots=require_4_bots):
                    return True

                if attempt < max_declines:
                    self.log(f"-> Bắt đầu bấm [Ghép Cặp Nhanh] lại (đã trượt/từ chối {attempt}/{max_declines} lần)...")
                    time.sleep(0.4)
                else:
                    self.log(f"-> [Đã từ chối {max_declines} lần - {stage_name}] Bấm ESC 1 lần thoát ra ngoài để thao tác vào lại ải...")
                    self.press_esc(delay=1.4)
                    time.sleep(0.8)

        self.log(f"[!] Không ghép được 4 Bot {stage_name} sau {max_cycles} vòng ({max_cycles * max_declines} lần).")
        return False

    def is_loi_choi_open(self, threshold=0.74):
        """Nhận diện bằng hình ảnh tiêu đề [LỐI CHƠI] góc trên bên trái màn hình (0,15 -> 290,130)."""
        tpl = self.templates.get("header_loi_choi")
        if tpl is None:
            return False
        bbox = (0, 15, 290, 130)
        screen = self.capture_screen(bbox)
        if screen is None or screen.size == 0:
            return False
        scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
        sh, sw = scr_gray.shape[:2]
        th, tw = tpl_gray.shape[:2]
        best = 0.0
        for sc in (0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15):
            nw = max(10, int(tw * sc))
            nh = max(8, int(th * sc))
            if nw >= sw or nh >= sh:
                continue
            rt = tpl_gray if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_gray, (nw, nh))
            res = cv2.matchTemplate(scr_gray, rt, cv2.TM_CCOEFF_NORMED)
            _, mx, _, _ = cv2.minMaxLoc(res)
            if mx > best:
                best = float(mx)
        if best >= threshold:
            self.log(f"-> [OK] Đã xác nhận bảng [LỐI CHƠI] đang mở (score={best:.2f})!")
            return True
        return False

    def _press_tab_key(self):
        self.force_foreground()
        win32api.keybd_event(win32con.VK_TAB, 0x0F, 0, 0)
        time.sleep(0.15)
        win32api.keybd_event(win32con.VK_TAB, 0x0F, win32con.KEYEVENTF_KEYUP, 0)

    def _open_battle_menu_via_tab(self, max_attempts=5):
        """
        Mở bảng [LỐI CHƠI] và xác nhận bằng hình ảnh `header_loi_choi` (tối đa 5 lần thử):
        - Lần 1: Đợi 1.2s -> bấm phím [Tab] -> kiểm tra ảnh [LỐI CHƠI].
        - Lần 2: Nếu chưa thấy -> click mồi Sảnh (683, 620) -> bấm icon [Menu Chiến Đấu] (1308, 308) -> kiểm tra lại.
        - Lần 3..5: Nếu vẫn chưa thấy -> chờ 1.5s, bấm ESC đóng popup/bảng lạ -> thử lại [Tab] / icon (1308, 308).
        Chỉ đi tiếp khi xác nhận 100% bảng [LỐI CHƠI] đã hiện trên màn hình!
        """
        for attempt in range(1, max_attempts + 1):
            self.check_hotkeys()
            self.force_foreground()

            # Nếu bảng LỐI CHƠI đã mở sẵn từ trước thì dùng luôn
            if attempt == 1 and self.is_loi_choi_open():
                return True

            if attempt == 1:
                self.log("-> Đợi 0.5s ổn định rồi bấm phím [Tab] mở bảng [LỐI CHƠI]...")
                self._sleep_hotkeys(0.5)
                self._press_tab_key()
                self._sleep_hotkeys(1.0)
            elif attempt == 2:
                self.log("-> [Thử lại 2/5] Chưa thấy bảng [LỐI CHƠI] -> Kích hoạt Sảnh (Space) & bấm icon [Menu Chiến Đấu] (1308, 308)...")
                self.press_key('space', hold=0.10, delay=0.35)
                self.click_coord("btn_menu_chien_dau", delay=1.2, move_wait=0.25)
            else:
                self.log(f"-> [Thử lại {attempt}/{max_attempts}] Chưa thấy bảng [LỐI CHƠI] -> Đóng bảng lạ (ESC) về Sảnh & mở lại...")
                self._sleep_hotkeys(0.8)
                self.press_esc(delay=0.9)
                if not self.is_lobby_loaded(threshold=0.62)[0]:
                    self.press_esc(delay=0.9)
                if self.is_lobby_loaded(threshold=0.62)[0]:
                    self.check_and_close_popups(max_passes=1)
                self.press_key('space', hold=0.10, delay=0.35)
                if attempt % 2 == 1:
                    self._press_tab_key()
                    self._sleep_hotkeys(1.2)
                else:
                    self.click_coord("btn_menu_chien_dau", delay=1.2, move_wait=0.25)

            if self.is_loi_choi_open():
                return True

        self.log(f"[!] Không mở được bảng [LỐI CHƠI] sau {max_attempts} lần thử!")
        return False

    def _open_chinh_phat_team(self):
        if not self._open_battle_menu_via_tab():
            return
        self.click_coord("btn_khieu_chien", delay=1.1, move_wait=0.24)
        self.click_coord("tab_chinh_phat_gioi_han", delay=1.0, move_wait=0.24)
        self.click_coord("tab_boss_3", delay=1.0, move_wait=0.24)
        self.click_coord("btn_nhan_doi_qua", delay=0.9, move_wait=0.24)
        self.click_coord("btn_lap_doi_chinh_phat", delay=1.3, move_wait=0.25)

    def _open_nguc_toi_team(self):
        if not self._open_battle_menu_via_tab():
            return
        self.click_coord("tab_tham_hiem", delay=1.1, move_wait=0.24)
        self.click_coord("btn_nhan_doi_qua_nguc", delay=0.9, move_wait=0.24)
        self.click_coord("btn_khieu_chien_nhom", delay=1.3, move_wait=0.25)

    def _find_template_center(self, tpl_name, bbox, threshold=0.65, wait_seconds=3.0):
        """Quét vùng `bbox` bằng White-Mask (dự phòng Grayscale) tìm tâm (cx, cy) của template."""
        tpl = self.templates.get(tpl_name)
        if tpl is None:
            return False, 0, 0, 0.0
        tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY) if tpl.ndim == 3 else tpl
        tpl_mask = (tpl_gray > 165).astype(np.uint8) * 255
        th, tw = tpl_gray.shape[:2]
        t0 = time.time()
        best_score = 0.0
        while True:
            self.check_hotkeys()
            screen = self.capture_screen(bbox)
            if screen is not None and screen.size > 0:
                scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
                sh, sw = scr_gray.shape[:2]
                if tw < sw and th < sh:
                    scr_mask = (scr_gray > 165).astype(np.uint8) * 255
                    res_m = cv2.matchTemplate(scr_mask, tpl_mask, cv2.TM_CCOEFF_NORMED)
                    _, mx_m, _, loc_m = cv2.minMaxLoc(res_m)
                    res_g = cv2.matchTemplate(scr_gray, tpl_gray, cv2.TM_CCOEFF_NORMED)
                    _, mx_g, _, loc_g = cv2.minMaxLoc(res_g)
                    mx, loc = (mx_m, loc_m) if mx_m >= mx_g else (mx_g, loc_g)
                    best_score = max(best_score, float(mx))
                    if mx >= threshold:
                        cx = bbox[0] + loc[0] + tw // 2
                        cy = bbox[1] + loc[1] + th // 2
                        return True, cx, cy, float(mx)
            if time.time() - t0 >= wait_seconds:
                return False, 0, 0, best_score
            time.sleep(0.25)

    def _open_dai_te_ac_hoa_team(self):
        if not self._open_battle_menu_via_tab():
            return
        self.click_coord("tab_tham_hiem", delay=1.2, move_wait=0.25)
        ok_tdb, tx, ty, sc_tdb = self._find_template_center("tab_thanh_duong_bang", (10, 120, 260, 720), threshold=0.65, wait_seconds=3.5)
        if ok_tdb:
            self.log(f"-> [Mắt Thần Thám Hiểm] Thấy [Thánh Đường Băng] tại ({tx}, {ty}) (score={sc_tdb:.2f}) -> Bấm vào tâm!")
            self.click(tx, ty, delay=0.5, move_wait=0.25, label="Thánh Đường Băng (ảnh)")
            self.click(tx, ty, delay=1.0, move_wait=0.25, label="Xác nhận Thánh Đường Băng (ảnh)")
        else:
            self.log(f"-> [Fallback] Không thấy mẫu [Thánh Đường Băng] (best={sc_tdb:.2f}) -> Bấm tọa độ cũ (142, 526)...")
            self.click_coord("thanh_duong_bang", delay=0.5, move_wait=0.25)
            self.click_coord("thanh_duong_bang", delay=1.0, move_wait=0.25)

        ok_dt, dx, dy, sc_dt = self._find_template_center("card_dai_te_ac_hoa", (240, 200, 620, 650), threshold=0.65, wait_seconds=2.5)
        if ok_dt:
            self.log(f"-> [Mắt Thần Thám Hiểm] Thấy [Đại Tế Ác Hóa] tại ({dx}, {dy - 20}) (score={sc_dt:.2f}) -> Bấm vào thẻ!")
            self.click(dx, dy - 20, delay=1.0, move_wait=0.24, label="Đại Tế Ác Hóa (ảnh)")
        else:
            self.click_coord("dai_te_ac_hoa", delay=1.0, move_wait=0.24)
        self.click_coord("btn_nhan_doi_qua", delay=0.9, move_wait=0.22)
        self.click_coord("khieu_chien_nhom_dai_te", delay=1.3, move_wait=0.25)

    def open_coi_hu_khong_team(self):
        """Mở sảnh lập đội Cõi Hư Không (Khe Nứt)."""
        self.log("-> Bấm nhẹ phím [Shift] 1 lần trước khi mở menu chọn ải Cõi Hư Không...")
        self.press_key('shift', hold=0.1, delay=0.4)
        if not self._open_battle_menu_via_tab():
            return
        self.log("-> Bấm Khiêu Chiến...")
        self.click_coord("btn_khieu_chien", delay=1.1, move_wait=0.24)
        self.log("-> Chọn Tab Cõi Hư Không (147, 364)...")
        self.click_coord("tab_coi_hu_khong", delay=1.0, move_wait=0.24)
        self.log("-> Chọn Thẻ Khe Nứt (802, 299)...")
        self.click_coord("card_khe_nut", delay=1.0, move_wait=0.24)
        self.log("-> Bấm Lập Đội Khe Nứt (911, 697)...")
        self.click_coord("btn_lap_doi_khe", delay=1.3, move_wait=0.25)

    def matchmake_coi_hu_khong(self):
        """
        Ghép cặp lọc Bot 4 người vào Khe Nứt với cơ chế chống văng (giống Chinh Phạt & Ngục Tối).
        """
        return self._matchmake_stage_with_reset("Cõi Hư Không", self.open_coi_hu_khong_team, match_btn="btn_ghep_cap_nhanh_khe")

    def run_enter_coi_hu_khong(self):
        """Quy trình thử nghiệm: Mở sảnh và chuẩn bị vào ải Cõi Hư Không (có lọc người)."""
        self.log("\n=== [QUY TRÌNH VÀO ẢI CÕI HƯ KHÔNG (KHE NỨT): GHÉP LỌC BOT 4 NGƯỜI] ===")
        return self.matchmake_coi_hu_khong()

    def run_coi_hu_khong_stage1(self):
        """
        Giai đoạn 1 Cõi Hư Không:
        - Khởi động ván bay (giữ Shift 3s)
        - Giữ W + Space bay trên không 4s qua các bậc lơ lửng đầu tiên
        - Dừng chờ khoảng 10s
        """
        self.log("\n=== [CÕI HƯ KHÔNG: BẬT VÁN & BAY QUA CÁC BẬC ĐẦU TIÊN] ===")
        self.activate_hoverboard(hold_seconds=3.0)
        self.fly_forward_hoverboard(seconds=4.0)

        self.log("-> Đã qua các bậc lơ lửng đầu tiên: Dừng nghỉ khoảng 10s...")
        wait_start = time.time()
        while time.time() - wait_start < 10.0:
            self.check_hotkeys()
            time.sleep(0.5)

        self.log("[OK] Hoàn thành vượt bậc lơ lửng đầu tiên!")
        return True

    def fly_straight_high_to_jalm(self, seconds=7.0):
        """
        Combo bật ván bay rồi phi thẳng 1 mạch tới Jalm:
        1. Giữ Shift 3.0s (bật ván)
        2. Bấm Space bay lên (0.8s)
        3. Giữ W + Space phi thẳng 1 mạch trong `seconds` giây tới Jalm
        """
        self.check_hotkeys()
        self.force_foreground()

        self.log("-> Bấm phím [Shift] 1 lần khởi động ván bay...")
        self.press_key('shift', hold=0.15, delay=0.5)

        self.log("-> Bấm [Space] để ván bay bổng lên cao...")
        pydirectinput.keyDown("space")
        time.sleep(0.8)
        pydirectinput.keyUp("space")
        time.sleep(0.2)

        self.log(f"-> Giữ [W + Space] bay thẳng 1 mạch trên cao trong {seconds:.1f}s tới Bóng Của Jalm...")
        pydirectinput.keyDown("w")
        pydirectinput.keyDown("space")
        try:
            t0 = time.time()
            while time.time() - t0 < seconds:
                self.check_hotkeys()
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.3)

    def fly_from_jalm_to_platform2(
        self,
        curve_wa_seconds=2.0,
        v_pause_seconds=2.0,
        sprint_to_mob_seconds=19.0,
        steer_d_seconds=2.0,
        wait_mob_seconds=7.5,
        left_a_seconds=0.5,
        left_wait_after_seconds=5.0,
        v_wait_seconds=2.0,
        fly_straight_seconds=12.0,
        fly_steer_a_seconds=1.0,
        use_new_jalm_route=False
    ):
        """
        Quy trình chuẩn từ Jalm vào thẳng khu vực Boss 1:
        1. Tại Jalm: Giữ W + A trong 2.0s để bo cua trái, sau đó dừng di chuyển
        2. Bấm phím V và đợi 2.0s căn chỉnh camera trước khi chạy
        3. Giữ W + Shift chạy nhanh vào bãi quái, kết hợp nhấp nhẹ phím D để bo góc phải
        4. Tới bãi quái: Dừng lại đợi 7.5s cho Bot clear quái
        5. Đợi thêm 2.0s -> Bấm Space -> Nhấp giữ phím A sang trái 0.5s -> Thả phím rồi đợi 10.0s
        6. Bấm phím V căn chỉnh góc nhìn vào cửa Boss & đợi thêm 2.0s
        7. Dùng phím Space 1 lần (0.8s) lấy độ cao cất cánh
        8. Giữ phím W đi thẳng khoảng 10.0s, tại giây thứ 3.0 nhấp phím A (1.0s) rồi tiếp tục vào Boss 1
        """
        self.check_hotkeys()
        self.force_foreground()

        if use_new_jalm_route:
            self.log("-> [Tại Jalm - Lộ Trình Mới] V(1.5s) -> Giữ W + nhấp Shift -> W(5.0s) -> W+D(2.0s) -> W(3.0s) -> Đợi 7s...")
            self.press_key('v', hold=0.18, delay=1.5)
            pydirectinput.keyDown("w")
            try:
                def _hold_dir(dir_key, sec):
                    if dir_key:
                        pydirectinput.keyDown(dir_key)
                    t_s = time.time()
                    try:
                        while time.time() - t_s < sec:
                            self.check_hotkeys()
                            time.sleep(0.03)
                    finally:
                        if dir_key:
                            pydirectinput.keyUp(dir_key)

                pydirectinput.keyDown("shift")
                time.sleep(0.10)
                pydirectinput.keyUp("shift")
                _hold_dir(None, 5.0)
                _hold_dir("d", 2.0)
                _hold_dir(None, 3.0)
            finally:
                self.release_movement_keys()
                time.sleep(0.15)

            self.log("-> [Lộ Trình Mới] Đứng yên đợi 7.0s dọn quái...")
            self._sleep_hotkeys(7.0)

            self.log("-> [Lộ Trình Mới] Giữ Shift (3.0s) bật ván -> bấm V (1.5s) -> W(3s) -> W+Space(1s) -> W+A(0.75s) -> W(4s) vào Boss 1...")
            self.activate_hoverboard(hold_seconds=3.0)
            self.press_key('v', hold=0.18, delay=1.5)
            pydirectinput.keyDown("w")
            try:
                t_s = time.time()
                while time.time() - t_s < 3.0:
                    self.check_hotkeys()
                    time.sleep(0.03)
                pydirectinput.keyDown("space")
                t_s = time.time()
                while time.time() - t_s < 1.0:
                    self.check_hotkeys()
                    time.sleep(0.03)
                pydirectinput.keyUp("space")
                pydirectinput.keyDown("a")
                t_s = time.time()
                while time.time() - t_s < 1.0:
                    self.check_hotkeys()
                    time.sleep(0.03)
                pydirectinput.keyUp("a")
                t_s = time.time()
                while time.time() - t_s < 4.25:
                    self.check_hotkeys()
                    time.sleep(0.03)
            finally:
                self.release_movement_keys()
                time.sleep(0.15)
            return
        else:
            return self._fly_from_jalm_old_steps(
                curve_wa_seconds, v_pause_seconds, sprint_to_mob_seconds,
                steer_d_seconds, wait_mob_seconds, left_a_seconds,
                left_wait_after_seconds, v_wait_seconds
            )

    def _fly_from_jalm_old_steps(
        self, curve_wa_seconds, v_pause_seconds, sprint_to_mob_seconds,
        steer_d_seconds, wait_mob_seconds, left_a_seconds,
        left_wait_after_seconds, v_wait_seconds
    ):
        # 1. Sau khi đến Jalm: giữ W + A trong 2s để bo cua trái
        self.log("-> [Tại Jalm] Giữ [W + A] 2.0s để bẻ lái sang trái ôm theo lòng đường cong...")
        pydirectinput.keyDown("w")
        pydirectinput.keyDown("a")
        try:
            t0 = time.time()
            while time.time() - t0 < curve_wa_seconds:
                self.check_hotkeys()
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.1)

        # 2. Bấm phím V và đợi 2.0s căn chỉnh hướng nhìn trước khi bắt đầu chạy
        self.log(f"-> Bấm phím [V] căn chỉnh hướng nhìn & đợi {v_pause_seconds:.1f}s trước khi chạy...")
        self.press_key('v', hold=0.18, delay=v_pause_seconds)

        # 2b. Nhấn giữ phím D trong 1.5s rồi bấm Shift 1 lần ngắt ván trước khi chạy sang bãi quái
        self.log("-> Nhấn giữ phím [D] trong 1.5s...")
        pydirectinput.keyDown("d")
        try:
            t_d = time.time()
            while time.time() - t_d < 1.5:
                self.check_hotkeys()
                time.sleep(0.05)
        finally:
            pydirectinput.keyUp("d")
            time.sleep(0.10)

        self.log("-> Bấm phím [Shift] 1 lần ngắt ván trước khi vào Bước 4...")
        self.press_key('shift', hold=0.1, delay=0.3)

        self.log("-> Bấm phím [V] canh góc nhìn trước khi vào Bước 4...")
        self.press_key('v', hold=0.18, delay=1.5)

        # 3. Bước 4 (Tổng 19.0s):
        #    - 0.0s -> 2.0s: Giữ W + Shift (giây 1.0 -> 1.75 nhấp nhẹ A 0.75s)
        #    - 2.0s -> 13.0s: Thả phím -> Bấm nhẹ Shift 1 cái -> Đợi 11.0s
        #    - 13.0s -> 16.0s: Giữ Shift 3.0s để khởi động ván bay
        #    - 16.0s -> 19.0s: Bo góc phải W + Shift + D (2.0s) -> bấm nhẹ Space (0.2s) -> đi thẳng W + Shift thêm 0.8s đến hết 19.0s
        self.log(f"-> Bắt đầu Bước 4 (Tổng {sprint_to_mob_seconds:.1f}s): 0-2s chạy [W+Shift] (giây 1 nhấp [A] 0.75s) -> bấm nhẹ [Shift] đợi 11s -> giữ [Shift] 3s -> bo phải [D] ({steer_d_seconds:.1f}s) -> bấm nhẹ [Space] -> đi thẳng đến hết {sprint_to_mob_seconds:.1f}s...")
        t0 = time.time()
        pydirectinput.keyDown("w")
        pydirectinput.keyDown("shift")
        try:
            # Chặng 4a: 0.0s -> 2.0s (tại 1.0s -> 1.75s nhấp nhẹ A 0.75s)
            steered_a = False
            while time.time() - t0 < 2.0:
                self.check_hotkeys()
                elapsed = time.time() - t0
                if 1.0 <= elapsed < 1.75 and not steered_a:
                    pydirectinput.keyDown("a")
                    steered_a = True
                elif elapsed >= 1.75 and steered_a:
                    pydirectinput.keyUp("a")
                    steered_a = False
                time.sleep(0.05)

            if steered_a:
                pydirectinput.keyUp("a")

            # Chặng 4b: Thả phím -> bấm nhẹ Shift 1 cái -> W+D (4.0s) -> thả D -> W+A (1.5s) -> thả A đi thẳng W (3.5s) -> thẳng Bãi quái
            pydirectinput.keyUp("shift")
            pydirectinput.keyUp("w")
            time.sleep(0.05)
            self.log("-> [Bước 4] Trước khi bo phải: Bấm nhẹ [Shift] 1 cái...")
            pydirectinput.keyDown("shift")
            time.sleep(0.1)
            pydirectinput.keyUp("shift")

            self.log("-> [Bước 4b] W+D (4.0s, spam V) -> thả D đi thẳng W (3.5s, spam Space) -> thẳng Bãi quái...")
            pydirectinput.keyDown("w")
            pydirectinput.keyDown("d")
            try:
                t_wd = time.time()
                while time.time() - t_wd < 4.0:
                    self.check_hotkeys()
                    self.press_key("v", hold=0.06, delay=0.18)
            finally:
                pydirectinput.keyUp("d")
            try:
                t_w_extra = time.time()
                while time.time() - t_w_extra < 3.5:
                    self.check_hotkeys()
                    self.press_key("space", hold=0.06, delay=0.12)
            finally:
                pydirectinput.keyUp("w")
        finally:
            self.release_movement_keys()
            time.sleep(0.2)

        # 4. Khi đã tới bãi quái: Dừng lại đợi 7.5s cho Bot clear quái
        self.log(f"-> Đã tới bãi quái: Dừng lại đợi {wait_mob_seconds:.1f}s cho Bot dọn quái & ổn định...")
        t_wait = time.time()
        while time.time() - t_wait < wait_mob_seconds:
            self.check_hotkeys()
            time.sleep(0.5)

        # 5. Đợi 5.0s ổn định -> Giữ Shift 3.0s khởi động ván -> Bấm Space -> Đợi 10.0s (bỏ D 0.5s & A 0.5s)
        self.log("-> Đợi thêm 5.0s ổn định vị trí...")
        t_wait_stab = time.time()
        while time.time() - t_wait_stab < 5.0:
            self.check_hotkeys()
            time.sleep(0.2)
        self.activate_hoverboard(hold_seconds=3.0)
        self.log("-> Bấm phím [Space]...")
        self.press_key('space', hold=0.2, delay=0.1)
        self.log(f"-> Đợi {left_wait_after_seconds:.1f}s trước khi căn góc nhìn...")
        t_wait_a = time.time()
        while time.time() - t_wait_a < left_wait_after_seconds:
            self.check_hotkeys()
            time.sleep(0.2)

        # 6. Bấm phím V và đợi thêm 2.0s cho camera quay thẳng vào cửa Boss
        self.log(f"-> Bấm phím [V] quay vào cửa Boss & đợi thêm {v_wait_seconds:.1f}s...")
        self.press_key('v', hold=0.18, delay=v_wait_seconds)

        # 8. (Đã bỏ Bước 7 & Bước 8b):
        #    8.1: Giữ W đi thẳng 1.0s -> 8.2: Đợi 3.0s
        #    8.3: Bấm Space (0.2s) -> Giữ W bay thẳng 1.0s
        #    8.4: Nhấp giữ A 0.75s -> Tiếp tục giữ W bay thẳng 4.0s vào sảnh Boss 1 -> Sang Bước 9
        self.log("-> [Bước 8] W 1.0s -> Đợi 3.0s -> Space -> Bay thẳng W 1.0s -> Nhấp A 0.75s -> Bay thẳng W 4.0s vào Boss 1...")
        try:
            # 8.1: Giữ W đi thẳng 1.0s
            pydirectinput.keyDown("w")
            t0 = time.time()
            while time.time() - t0 < 1.0:
                self.check_hotkeys()
                time.sleep(0.05)
            pydirectinput.keyUp("w")

            # 8.2: Đợi 3.0s
            self.log("-> [Bước 8] Đã đi thẳng 1.0s: Đứng đợi 3.0s...")
            t_wait3 = time.time()
            while time.time() - t_wait3 < 3.0:
                self.check_hotkeys()
                time.sleep(0.05)

            # 8.3: Bấm Space -> Bay thẳng W 1.0s
            self.log("-> [Bước 8] Bấm [Space] -> Giữ [W] bay thẳng 1.0s...")
            pydirectinput.keyDown("space")
            time.sleep(0.2)
            pydirectinput.keyUp("space")
            time.sleep(0.05)

            pydirectinput.keyDown("w")
            t_fly1 = time.time()
            while time.time() - t_fly1 < 1.0:
                self.check_hotkeys()
                time.sleep(0.05)

            # 8.4: Nhấp giữ A 0.75s rồi tiếp tục giữ W bay thẳng 4.0s vào Boss 1
            self.log("-> [Bước 8] Nhấp giữ [A] 0.75s -> Tiếp tục giữ [W] bay thẳng 4.0s vào Boss 1...")
            pydirectinput.keyDown("a")
            t_a = time.time()
            while time.time() - t_a < 0.75:
                self.check_hotkeys()
                time.sleep(0.05)
            pydirectinput.keyUp("a")

            t_fly2 = time.time()
            last_p_chk = 0.0
            boss1_cutscene_skipped = False
            while time.time() - t_fly2 < 4.0:
                self.check_hotkeys()
                now_s = time.time()
                if now_s - last_p_chk >= 0.40:
                    last_p_chk = now_s
                    if self.is_cutscene_skip_open(threshold=0.65)[0]:
                        boss1_cutscene_skipped = True
                        break
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.3)

        if boss1_cutscene_skipped:
            self.log("-> [Mắt Thần Cutscene Boss 1] Thấy [P Bỏ qua] -> Bấm P & chuyển thẳng sang bước Boss 1!")
            self.press_key('p', hold=0.06, delay=0.25)
            return True

        self.log("[OK] Đã hoàn thành Bước 8 (W 1s -> Đợi 3s -> Space -> W 1s -> A 0.5s -> W 4s vào Boss 1)!")
        return True

    def run_coi_hu_khong_to_cau_be(self, use_new_jalm_route=False):
        """
        Đi 1 mạch từ xuất phát qua Jalm vào thẳng khe Boss:
        1. Bật ván bay: Shift 3s
        2. Bay qua bậc lơ lửng 1: W + Space 4s
        3. Dừng nghỉ 5s chờ bot clear quái 1
        4. Bật ván (Shift 3s) -> Bấm Space bay lên -> Phi thẳng 1 mạch 7s tới Jalm
        5. Tại Jalm: Giữ W+A 2s ôm cua trái -> Bấm V -> Đi bộ 6s -> Lách D 1s -> Bấm V -> Giữ W + Shift 2 lần vào bãi quái -> Đợi 6s -> Bấm V quay cửa Boss -> Bật ván (Shift 3s) + Space -> Giữ W bay thẳng 10s vào khu vực Boss 1
        """
        self.log("\n=== [CÕI HƯ KHÔNG: CHẠY HOÀN CHỈNH TỚI KHU VỰC BOSS 1] ===")
        # Chặng 1: Xuất phát qua bục 1
        self.activate_hoverboard(hold_seconds=3.0)
        self.fly_forward_hoverboard(seconds=4.0)

        # Bấm Shift 1 cái ngắt ván trước khi đợi 5s
        self.log("-> Bấm Shift 1 cái ngắt ván...")
        self.press_key('shift', hold=0.1, delay=0.3)

        # Dừng nghỉ 5s chờ bot clear quái 1
        self.log("-> Đã qua bậc lơ lửng đầu tiên: Dừng nghỉ 5.0s cho Bot clear sạch quái...")
        wait_start = time.time()
        while time.time() - wait_start < 5.0:
            self.check_hotkeys()
            time.sleep(0.5)

        # Bấm nhẹ phím D trước khi vào Bước 2
        self.log("-> Bấm nhẹ phím [D] trước khi vào Bước 2...")
        self.press_key('d', hold=0.15, delay=0.15)

        # Chặng 2: Bật ván 1 lần + Space phi thẳng tới Jalm (8.5s cho lộ trình mới, 7s cho lộ trình cũ)
        self.fly_straight_high_to_jalm(seconds=8.5 if use_new_jalm_route else 7.0)

        # Chặng 3: Tại Jalm: W+A 2s -> Bấm V đợi 2s -> Giữ W+Shift vào bãi quái kết hợp D nhẹ -> Đợi 7.5s -> Đợi 2s + Space -> Nhấp A 0.5s -> Thả phím đợi 10s -> Bấm V đợi 2s -> Space 0.8s -> Giữ W 10s (giây 3 nhấp A 1s) vào Boss 1
        self.fly_from_jalm_to_platform2(
            curve_wa_seconds=2.0,
            v_pause_seconds=2.0,
            sprint_to_mob_seconds=19.0,
            steer_d_seconds=2.0,
            wait_mob_seconds=7.5,
            left_a_seconds=0.5,
            left_wait_after_seconds=5.0,
            v_wait_seconds=2.0,
            fly_straight_seconds=12.0,
            fly_steer_a_seconds=1.0,
            use_new_jalm_route=use_new_jalm_route
        )

        self.log("[OK] Đã hoàn thành toàn bộ lộ trình Cõi Hư Không vào khu vực Boss 1!")
        return True

    # --------------------------------------------------------------------------
    # ĐI ẢI CÕI HƯ KHÔNG (QUY TRÌNH ĐẦY ĐỦ GHÉP VỚI BOT 4 NGƯỜI)
    # --------------------------------------------------------------------------
    def _match_white_mask_template(self, tpl_name, bbox, threshold=0.62):
        tpl = self.templates.get(tpl_name)
        if tpl is None:
            return False, 0.0
        screen = self.capture_screen(bbox)
        if screen is None or screen.size == 0:
            return False, 0.0
        sub_m = self._to_white_mask(screen)
        tpl_m = self._to_white_mask(tpl)
        if np.count_nonzero(tpl_m) < 25 or np.count_nonzero(sub_m) < 25:
            return False, 0.0
        best = 0.0
        sh, sw = sub_m.shape[:2]
        th, tw = tpl_m.shape[:2]
        for sc in (0.95, 1.00, 1.05):
            nw = max(8, int(tw * sc))
            nh = max(8, int(th * sc))
            if nw >= sw or nh >= sh:
                continue
            rt = tpl_m if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_m, (nw, nh))
            res = cv2.matchTemplate(sub_m, rt, cv2.TM_CCOEFF_NORMED)
            _, mx, _, _ = cv2.minMaxLoc(res)
            if mx > best:
                best = float(mx)
        return (best >= threshold), best

    def _match_gray_template(self, tpl_name, bbox, threshold=0.64, scales=(0.90, 0.95, 1.00, 1.05, 1.10)):
        """So khớp Grayscale đa tỷ lệ (ổn định ngay cả khi nền trời ải sáng trắng)."""
        tpl = self.templates.get(tpl_name)
        if tpl is None:
            return False, 0.0
        screen = self.capture_screen(bbox)
        if screen is None or screen.size == 0:
            return False, 0.0
        scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
        sh, sw = scr_gray.shape[:2]
        th, tw = tpl_gray.shape[:2]
        best = 0.0
        for sc in scales:
            nw = max(8, int(tw * sc))
            nh = max(8, int(th * sc))
            if nw >= sw or nh >= sh:
                continue
            rt = tpl_gray if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_gray, (nw, nh))
            res = cv2.matchTemplate(scr_gray, rt, cv2.TM_CCOEFF_NORMED)
            _, mx, _, _ = cv2.minMaxLoc(res)
            if mx > best:
                best = float(mx)
        return (best >= threshold), best

    def is_dungeon_hud_open(self, threshold=0.62):
        """Nhận diện HUD trong ải (chung cho Chinh Phạt, Ngục Tối, Cõi) bằng cả Grayscale & White-Mask."""
        ok1, s1 = self._match_gray_template("dungeon_icon_exit", (715, 25, 825, 125), threshold=threshold + 0.03)
        if ok1:
            return True, s1
        ok2, s2 = self._match_gray_template("dungeon_icon_clock", (550, 25, 655, 125), threshold=threshold + 0.03)
        if ok2:
            return True, s2
        ok3, s3 = self._match_white_mask_template("dungeon_icon_exit", (725, 35, 815, 115), threshold=threshold)
        if ok3:
            return True, s3
        ok4, s4 = self._match_white_mask_template("dungeon_icon_clock", (560, 35, 645, 115), threshold=threshold)
        if ok4:
            return True, s4
        return False, max(s1, s2, s3, s4)

    def is_cutscene_skip_open(self, threshold=0.65):
        """Nhận diện chữ [P Bỏ qua] góc trên phải khi đang chạy Cutscene (Grayscale & White-Mask)."""
        ok1, s1 = self._match_gray_template("cutscene_skip_p", (1120, 40, 1330, 145), threshold=threshold)
        if ok1:
            return True, s1
        return self._match_white_mask_template("cutscene_skip_p", (1130, 50, 1320, 135), threshold=threshold)

    def wait_for_dungeon_entered(self, stage_label="Ải", min_wait=2.0, timeout=40.0, post_buffer=0.6):
        """
        1 vòng quét duy nhất sau khi bấm [CHUẨN BỊ] (tối đa `timeout=40.0s`, đủ cả lúc chờ người chơi khác bấm):
        - Thấy [P Bỏ qua] -> bấm ngay phím [P] skip cutscene.
        - Thấy [HUD trong ải (Cửa Thoát / Đồng Hồ)] rõ 2 nhịp liên tiếp -> xác nhận vào ải (True).
        - Thấy [Bảng Thưởng / CHIẾN THẮNG] (đồng đội mạnh clear quá nhanh) -> trả về True ngay để đi tắt bảng thưởng!
        - Chỉ trả về False (hủy lượt) nếu chưa từng thấy dấu hiệu trong ải nào và bị đá về Sảnh Chính sau 15s hoặc hết 40s.
        """
        self.log(f"-> [Mắt Thần Đầu Ải - {stage_label}] Quét vào ải (tự skip Cutscene, tối đa {timeout:.0f}s)...")
        t0 = time.time()
        self._sleep_hotkeys(min_wait)
        hud_hits = 0
        saw_dungeon_sign = False
        while time.time() - t0 < timeout:
            self.check_hotkeys()
            self.force_foreground()
            elapsed = time.time() - t0

            if self.is_cutscene_skip_open(threshold=0.65)[0]:
                saw_dungeon_sign = True
                self.log(f"-> [Cutscene] Phát hiện [P Bỏ qua] đầu ải {stage_label} -> Bấm phím [P] bỏ qua!")
                self.press_key('p', hold=0.07, delay=0.25)
                hud_hits = 0
                continue

            ok_hud, score = self.is_dungeon_hud_open(threshold=0.62)
            if ok_hud and not self.is_lobby_loaded(threshold=0.62)[0]:
                saw_dungeon_sign = True
                hud_hits += 1
                if hud_hits >= 2:
                    self.log(f"-> [OK] Đã vào trong ải {stage_label} sau {elapsed:.1f}s (HUD score={score:.2f})! Ổn định {post_buffer:.1f}s...")
                    self._sleep_hotkeys(post_buffer)
                    return True
            else:
                hud_hits = 0

            # Trường hợp đồng đội quá mạnh clear Boss ngay lúc mình vừa load xong -> đã hiện Bảng Thưởng / CHIẾN THẮNG
            if elapsed >= 5.0:
                if self.is_dungeon_reward_open(threshold=0.72)[0] or self.is_coi_victory_open(threshold=0.72)[0]:
                    self.log(f"-> [OK] Phát hiện {stage_label} đã vào thẳng màn hình Thưởng/Chiến Thắng sau {elapsed:.1f}s!")
                    return True

            # Chỉ hủy lượt sớm khi chưa từng thấy dấu hiệu trong ải và đã bị đá hẳn về Sảnh Chính sau 15s
            if not saw_dungeon_sign and elapsed >= 15.0 and self.is_lobby_loaded(threshold=0.62)[0]:
                self.log(f"-> [Hủy sớm] Sau {elapsed:.1f}s thấy đã bị đá về Sảnh Chính (trận bị hủy ghép)!")
                return False

            self._sleep_hotkeys(0.35)
        self.log(f"[!] Hết {timeout:.0f}s quét HUD đầu ải {stage_label} (chưa vào được ải).")
        return False

    def run_coi_hu_khong_once(self, use_victory_detect=True, use_new_jalm_route=False, spam_space_4b=False):
        """
        Quy trình đầy đủ đi 1 ải Cõi Hư Không (Khe Nứt) ghép với Bot 4 người:
        1. Mở sảnh và ghép cặp lọc Bot 4 người (cơ chế chống văng giống Chinh Phạt & Ngục Tối)
        2. Chờ load vào ải (Mắt Thần đầu ải nếu bật, hoặc chờ 6.0s & bấm P)
        3. Thực hiện toàn bộ lộ trình ván bay tới sảnh Boss 1 (Bước 1 -> Bước 8)
        4. Chờ Bot hạ Boss 1 (7.0s)
        5. Thực hiện toàn bộ lộ trình di chuyển sang Boss 2 (Bước 10 -> Bước 15)
        6. Chờ Bot hạ Boss 2 (nhận diện bảng CHIẾN THẮNG nếu bật, hoặc đợi 40.0s) -> Thoát về Sảnh Chính
        """
        self._test_spam_space_4b = bool(spam_space_4b)
        try:
            return self._run_coi_hu_khong_once_impl(use_victory_detect=use_victory_detect, use_new_jalm_route=use_new_jalm_route)
        finally:
            self._test_spam_space_4b = False

    def _run_coi_hu_khong_once_impl(self, use_victory_detect=True, use_new_jalm_route=False):
        mode_tag = " [FULL MẮT THẦN]" if use_victory_detect else ""
        self.log(f"\n=== [ĐI ẢI CÕI HƯ KHÔNG (KHE NỨT): GHÉP VỚI BOT 4 NGƯỜI{mode_tag}] ===")
        if not self._matchmake_stage_with_reset("Cõi Hư Không", self.open_coi_hu_khong_team, match_btn="btn_ghep_cap_nhanh_khe"):
            return False

        if use_victory_detect:
            if not self.wait_for_dungeon_entered(stage_label="Cõi Hư Không", min_wait=2.0, timeout=40.0, post_buffer=0.8):
                self.log("-> [Hủy lượt] Chưa vào được ải Cõi Hư Không (có thể bị hủy ghép) -> Thoát phòng chờ & thử lại lượt này!")
                if not self.is_lobby_loaded(threshold=0.62)[0]:
                    self.press_esc(delay=1.2)
                    self.press_esc(delay=1.2)
                return False
        else:
            self.log("-> Đang load vào ải Cõi Hư Không (chờ 6.0s & bấm P skip cutscene)...")
            time.sleep(6.0)
            for _ in range(8):
                self.check_hotkeys()
                self.press_key('p', hold=0.07, delay=0.15)

        # Chạy toàn bộ lộ trình ván bay tới sảnh Boss 1
        self.run_coi_hu_khong_to_cau_be(use_new_jalm_route=use_new_jalm_route)

        if use_new_jalm_route:
            self.log("-> [Lộ Trình Mới - Boss 1] Quét [P Bỏ qua] -> W(10s) -> W+D(2s) -> W(4s, quét P) -> sang Boss 2...")
            t_p0 = time.time()
            while time.time() - t_p0 < 5.0:
                self.check_hotkeys()
                if self.is_cutscene_skip_open(threshold=0.65)[0]:
                    self.log("-> [Mắt Thần Cutscene] Thấy [P Bỏ qua] -> Bấm P!")
                    self.press_key('p', hold=0.06, delay=0.25)
                    break
                time.sleep(0.30)

            boss2_cutscene_seen = False
            pydirectinput.keyDown("w")
            try:
                t_s = time.time()
                last_p_chk = 0.0
                while time.time() - t_s < 10.0:
                    self.check_hotkeys()
                    now_s = time.time()
                    if (now_s - t_s) >= 6.0 and (now_s - last_p_chk) >= 0.4:
                        last_p_chk = now_s
                        if self.is_cutscene_skip_open(threshold=0.65)[0]:
                            boss2_cutscene_seen = True
                            break
                    time.sleep(0.05)

                if not boss2_cutscene_seen:
                    pydirectinput.keyDown("d")
                    t_s = time.time()
                    while time.time() - t_s < 2.0:
                        self.check_hotkeys()
                        now_s = time.time()
                        if now_s - last_p_chk >= 0.4:
                            last_p_chk = now_s
                            if self.is_cutscene_skip_open(threshold=0.65)[0]:
                                boss2_cutscene_seen = True
                                break
                        time.sleep(0.05)
                    pydirectinput.keyUp("d")

                if not boss2_cutscene_seen:
                    t_s = time.time()
                    while time.time() - t_s < 4.0:
                        self.check_hotkeys()
                        now_s = time.time()
                        if now_s - last_p_chk >= 0.4:
                            last_p_chk = now_s
                            if self.is_cutscene_skip_open(threshold=0.65)[0]:
                                boss2_cutscene_seen = True
                                break
                        time.sleep(0.05)
            finally:
                self.release_movement_keys()
                time.sleep(0.15)

            if boss2_cutscene_seen:
                self.log("-> [Mắt Thần Cutscene Boss 2] Thấy [P Bỏ qua] -> Bấm P & nhảy thẳng vào Boss 2!")
                self.press_key('p', hold=0.06, delay=0.25)
            else:
                self.log("-> [Lộ Trình Mới] Đợi 1.0s + nhấp Shift -> Đợi 10s (giây 5 nhấp Shift) -> W(2s) -> Đợi 10s -> W(1.5s)...")
                self._sleep_hotkeys(1.0)
                self.press_key('shift', hold=0.1, delay=0.2)
                t_w10 = time.time()
                sh_tapped = False
                while time.time() - t_w10 < 10.0:
                    self.check_hotkeys()
                    if not sh_tapped and (time.time() - t_w10) >= 5.0:
                        sh_tapped = True
                        self.press_key('shift', hold=0.1, delay=0.1)
                    time.sleep(0.1)
                self.move_forward_continuous(seconds=2.0)
                self._sleep_hotkeys(10.0)
                self.move_forward_continuous(seconds=1.5)

            return self.finish_coi_hu_khong_boss2_and_exit(
                wait_boss2_seconds=300.0 if use_victory_detect else 40.0,
                use_victory_detect=use_victory_detect,
                simple_w_3s=True,
            )

        # Sau khi tới sảnh Boss 1: Đợi 7.0s cho Bot dọn Boss 1
        self.log("-> Đang trong khu vực Boss 1: Đợi 7.0s cho Bot đánh gục Boss 1...")
        for _ in range(7):
            self.check_hotkeys()
            self.press_key('p', hold=0.05, delay=0.10)
            time.sleep(0.9)

        # Di chuyển từ Boss 1 sang Boss 2: Chạy 20s -> Đợi 3s -> D 1.5s -> Chạy 5s -> Đợi 1s + Shift -> Đợi 10s -> Đi bộ vào giữa 2s -> Đợi 10s -> Đi thẳng W 1.5s
        self.move_from_boss1_to_boss2(
            sprint_seconds=20.0,
            wait_before_turn_seconds=3.0,
            turn_d_seconds=1.5,
            sprint_extra_seconds=5.0,
            wait_after_sprint_seconds=10.0,
            walk_to_center_seconds=2.0,
            wait_final_seconds=10.0,
            walk_final_seconds=1.5
        )

        # Sau bước 15: Chờ Boss 2 (Mắt Thần CHIẾN THẮNG không giới hạn 60s ngắn -> tối đa 300s, tự hồi sinh nếu chết)
        return self.finish_coi_hu_khong_boss2_and_exit(
            wait_boss2_seconds=300.0 if use_victory_detect else 40.0,
            use_victory_detect=use_victory_detect,
        )

    # --------------------------------------------------------------------------
    # TEST RIÊNG: LỘ TRÌNH CÕI HƯ KHÔNG MẮT THẦN (CHỐNG KẸT MINI-MAP + NHIỆM VỤ)
    # --------------------------------------------------------------------------
    def is_coi_quest_active(self, tpl_name, threshold=0.74):
        """Nhận diện tiêu đề nhiệm vụ Cõi góc trái (Sấm Chớp / Sâu Trong / Trời Sập)."""
        return self._match_white_mask_template(tpl_name, (45, 210, 250, 268), threshold=threshold)

    def _coi_smart_move(self, keys, duration, check_stuck=True, stop_on_quest=None, stop_on_cutscene=True, stuck_dir="a", use_v_on_stuck=False):
        """Di chuyển giữ phím kèm Mắt Thần: tự skip Cutscene, tự Hồi Sinh, dừng khi đổi nhiệm vụ & chống kẹt Mini-map."""
        self.check_hotkeys()
        self.force_foreground()
        for k in keys:
            pydirectinput.keyDown(k)
        t0 = time.time()
        last_scan = 0.0
        last_mm_gray = None
        last_mm_move_ts = t0
        stuck_recoveries = 0
        reason = "done"
        try:
            while time.time() - t0 < duration:
                self.check_hotkeys()
                now = time.time()
                if now - last_scan >= 0.40:
                    last_scan = now
                    if stop_on_cutscene and self.is_cutscene_skip_open(threshold=0.65)[0]:
                        self.log("-> [Mắt Thần Cutscene Cõi] Thấy [P Bỏ qua] -> Bấm P!")
                        for k in reversed(keys):
                            pydirectinput.keyUp(k)
                        self.press_key("p", hold=0.06, delay=0.25)
                        reason = "cutscene"
                        break
                    if stop_on_quest and self.is_coi_quest_active(stop_on_quest, threshold=0.74)[0]:
                        self.log(f"-> [Mắt Thần Nhiệm Vụ Cõi] Đã chuyển sang [{stop_on_quest}]!")
                        reason = "quest"
                        break
                    rev_open, rx, ry, r_sc = self.is_revive_popup_open(threshold=0.62)
                    if rev_open:
                        for k in reversed(keys):
                            pydirectinput.keyUp(k)
                        self.log(f"-> [HỒI SINH CÕI] score={r_sc:.2f} -> Bấm Hồi Sinh Tại Chỗ!")
                        self.click(rx, ry, delay=1.2, move_wait=0.20, label="Hồi sinh tại chỗ")
                        for k in keys:
                            pydirectinput.keyDown(k)
                        last_mm_move_ts = time.time()
                        continue
                    if check_stuck and ("w" in keys) and stuck_recoveries < 2:
                        mm = self.capture_screen((1205, 32, 1340, 162))
                        if mm is not None and mm.size > 0:
                            mm_g = cv2.cvtColor(mm, cv2.COLOR_BGR2GRAY)
                            if last_mm_gray is not None and mm_g.shape == last_mm_gray.shape:
                                diff = float(np.mean(cv2.absdiff(mm_g, last_mm_gray)))
                                if diff >= 2.2:
                                    last_mm_move_ts = now
                                elif (now - last_mm_move_ts) >= 1.25:
                                    stuck_recoveries += 1
                                    self.log(f"-> [Chống Kẹt Mini-map #{stuck_recoveries}] Đứng yên (diff={diff:.2f}) -> Space + lách [{stuck_dir.upper()}]!")
                                    for k in reversed(keys):
                                        pydirectinput.keyUp(k)
                                    self.press_key("space", hold=0.12, delay=0.15)
                                    if use_v_on_stuck:
                                        self.press_key("v", hold=0.08, delay=0.15)
                                    pydirectinput.keyDown(stuck_dir)
                                    time.sleep(0.32)
                                    pydirectinput.keyUp(stuck_dir)
                                    for k in keys:
                                        pydirectinput.keyDown(k)
                                    last_mm_move_ts = time.time()
                            last_mm_gray = mm_g
                time.sleep(0.05)
        finally:
            for k in reversed(keys):
                pydirectinput.keyUp(k)
            time.sleep(0.05)
        return reason

    def _coi_smart_wait(self, max_seconds, stop_on_quest=None, stop_on_cutscene=True, label=""):
        """Đợi tối đa `max_seconds` với Mắt Thần: tự skip Cutscene, tự Hồi Sinh, dừng sớm khi đổi nhiệm vụ."""
        if label:
            self.log(f"-> [{label}] Đợi tối đa {max_seconds:.1f}s (canh Cutscene/Hồi Sinh/Nhiệm Vụ)...")
        t0 = time.time()
        while time.time() - t0 < max_seconds:
            self.check_hotkeys()
            if stop_on_cutscene and self.is_cutscene_skip_open(threshold=0.65)[0]:
                self.log("-> [Mắt Thần Cutscene Cõi] Thấy [P Bỏ qua] -> Bấm P!")
                self.press_key("p", hold=0.06, delay=0.25)
                return "cutscene"
            if stop_on_quest and self.is_coi_quest_active(stop_on_quest, threshold=0.74)[0]:
                self.log(f"-> [Mắt Thần Nhiệm Vụ Cõi] Đã tới [{stop_on_quest}] sau {time.time()-t0:.1f}s!")
                return "quest"
            rev_open, rx, ry, r_sc = self.is_revive_popup_open(threshold=0.62)
            if rev_open:
                self.log(f"-> [HỒI SINH CÕI] score={r_sc:.2f} -> Bấm Hồi Sinh Tại Chỗ!")
                self.click(rx, ry, delay=1.2, move_wait=0.20, label="Hồi sinh tại chỗ")
                continue
            self._sleep_hotkeys(0.40)
        return "timeout"

    def _coi_localize_on_fullmap(self, prev_pos=(450, 514), search_radius=135):
        """Định vị nhân vật trên bản đồ Mặt Nổi Hư Không bằng Binary Land-Mask của Mini-map."""
        fm_tpl = self.templates.get("coi_fullmap_land")
        if fm_tpl is None:
            return None, 0.0
        mm = self.capture_screen((1208, 35, 1332, 159))
        if mm is None or mm.size == 0:
            return None, 0.0
        fm_land = cv2.cvtColor(fm_tpl, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        mm_g = cv2.cvtColor(mm, cv2.COLOR_BGR2GRAY)
        mm_land = (cv2.GaussianBlur(mm_g, (5, 5), 0) > 95).astype(np.float32)

        px0, py0 = prev_pos
        x1 = max(0, int(px0 - search_radius))
        y1 = max(0, int(py0 - search_radius))
        x2 = min(fm_land.shape[1], int(px0 + search_radius))
        y2 = min(fm_land.shape[0], int(py0 + search_radius))
        roi = fm_land[y1:y2, x1:x2]

        best_score = -1.0
        best_pos = prev_pos
        for sc in (0.68, 0.74, 0.80, 0.84):
            nh, nw = int(124 * sc), int(124 * sc)
            if nh >= roi.shape[0] or nw >= roi.shape[1]:
                continue
            rm = cv2.resize(mm_land, (nw, nh), interpolation=cv2.INTER_AREA)
            res = cv2.matchTemplate(roi, rm, cv2.TM_CCOEFF_NORMED)
            _, mx, _, ml = cv2.minMaxLoc(res)
            if math.isfinite(mx) and mx > best_score:
                best_score = float(mx)
                best_pos = (x1 + ml[0] + nw // 2, y1 + ml[1] + nh // 2)
        return (best_pos if best_score >= 0.38 else None), best_score

    def _coi_rotate_camera_dx(self, dx_px, use_rel=None):
        """Kéo nhẹ chuột trái ở vùng trống (860, 260) để xoay góc nhìn camera sang trái/phải."""
        dx_px = int(dx_px)
        if abs(dx_px) < 6:
            return
        if use_rel is None:
            use_rel = getattr(self, "cam_use_rel", False)
        remaining = dx_px
        while abs(remaining) >= 6:
            chunk = max(-260, min(260, remaining))
            remaining -= chunk
            sx, sy = 860, 260
            self.force_foreground()
            pydirectinput.moveTo(sx, sy)
            time.sleep(0.03)
            pydirectinput.mouseDown(button="left")
            time.sleep(0.02)
            steps = max(4, min(22, abs(chunk) // 12))
            if use_rel:
                moved = 0
                for i in range(1, steps + 1):
                    target = int(chunk * i / steps)
                    delta = target - moved
                    moved = target
                    if delta != 0:
                        win32api.mouse_event(win32con.MOUSEEVENTF_MOVE, delta, 0, 0, 0)
                    time.sleep(0.015)
            else:
                for i in range(1, steps + 1):
                    pydirectinput.moveTo(sx + int(chunk * i / steps), sy)
                    time.sleep(0.015)
            pydirectinput.mouseUp(button="left")
            time.sleep(0.05)

    def calibrate_camera(self):
        """Đo tự động phương thức kéo chuột, chiều xoay và số pixel/1° (360°) ngay tại Sảnh Chính."""
        self.log("\n=== [HIỆU CHỈNH CAMERA TỰ ĐỘNG (ĐO 360° TẠI SẢNH)] ===")
        self.force_foreground()
        time.sleep(0.4)
        ref_roi = self.capture_screen((430, 140, 930, 320))
        if ref_roi is None or ref_roi.size == 0:
            self.log("[!] Không chụp được màn hình game để hiệu chỉnh.")
            return False
        ref_gray = cv2.cvtColor(ref_roi, cv2.COLOR_BGR2GRAY)
        patch = ref_gray[30:150, 130:370]  # (560..800, 170..290)

        def _match_ref():
            cur = self.capture_screen((430, 140, 930, 320))
            if cur is None or cur.size == 0:
                return 0.0, 130
            cg = cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY)
            res = cv2.matchTemplate(cg, patch, cv2.TM_CCOEFF_NORMED)
            _, mx, _, ml = cv2.minMaxLoc(res)
            return float(mx), int(ml[0])

        # 1. Kiểm tra phương thức kéo chuột nào làm xoay được camera (abs moveTo vs rel mouse_event)
        use_rel = False
        self._coi_rotate_camera_dx(140, use_rel=False)
        time.sleep(0.15)
        sc_abs, lx_abs = _match_ref()
        self.log(f"-> Thử kéo tuyệt đối (+140px): độ khớp nền cũ={sc_abs:.2f}, dịch X={lx_abs - 130:+d}px")

        if sc_abs >= 0.88:
            self._coi_rotate_camera_dx(140, use_rel=True)
            time.sleep(0.15)
            sc_rel, lx_rel = _match_ref()
            self.log(f"-> Thử kéo tương đối mouse_event (+140px): độ khớp nền cũ={sc_rel:.2f}, dịch X={lx_rel - 130:+d}px")
            if sc_rel < 0.88:
                use_rel = True
                sc_first, lx_first = sc_rel, lx_rel
                total_px = 140
            else:
                self.log("[!] Cả 2 cách kéo chuột đều không làm xoay camera. Hãy kiểm tra lại game đang ở chế độ Mobile chưa.")
                return False
        else:
            sc_first, lx_first = sc_abs, lx_abs
            total_px = 140

        # 2. Xác định chiều xoay: cảnh dịch sang trái (lx < 130) => kéo + là quay PHẢI (+1)
        cam_sign = 1 if (lx_first - 130) <= 0 else -1
        self.log(f"-> Phương thức: {'Tương đối (mouse_event)' if use_rel else 'Tuyệt đối (moveTo)'} | Chiều kéo + = quay {'PHẢI (+1)' if cam_sign == 1 else 'TRÁI (-1)'}")

        # 3. Tiếp tục kéo từng bước +90px cho tới khi quay hết 1 vòng 360° về lại cảnh cũ
        left_origin = (sc_first < 0.55)
        best_return_px = None
        best_return_sc = 0.0
        for step_idx in range(1, 45):
            self.check_hotkeys()
            self._coi_rotate_camera_dx(90, use_rel=use_rel)
            total_px += 90
            time.sleep(0.10)
            sc_now, _ = _match_ref()
            if not left_origin and sc_now < 0.55:
                left_origin = True
                self.log(f"-> Đã rời góc gốc tại {total_px}px (score={sc_now:.2f}), tiếp tục xoay đủ 360°...")
            elif left_origin and sc_now >= 0.72:
                if sc_now > best_return_sc:
                    best_return_sc = sc_now
                    best_return_px = total_px
                # Kiểm tra thêm 1 bước xem có đỉnh cao hơn không
                self._coi_rotate_camera_dx(45, use_rel=use_rel)
                total_px += 45
                time.sleep(0.10)
                sc_next, _ = _match_ref()
                if sc_next > best_return_sc:
                    best_return_sc = sc_next
                    best_return_px = total_px
                break

        if best_return_px is None:
            self.log(f"[!] Đã kéo tới {total_px}px nhưng chưa nhận ra điểm quay về 360° (thử đứng ở góc sảnh có cảnh rõ hơn).")
            return False

        px_per_deg = round(best_return_px / 360.0, 3)
        self.cam_px_per_deg = px_per_deg
        self.cam_sign = cam_sign
        self.cam_use_rel = use_rel
        self.log(f"[OK] HOÀN TẤT HIỆU CHỈNH: 1 vòng 360° = {best_return_px}px (khớp {best_return_sc:.2f}) => {px_per_deg:.3f} px/độ | sign={cam_sign} | rel={use_rel}")
        return True

    def _coi_aim_towards(self, cur_pos, target_pos, boss1_pos=(555, 168), wp_label="WP"):
        """Dùng la bàn V (quay thẳng về Bãi Quái 2 / mục tiêu nhiệm vụ) rồi xoay chuột đúng góc tới `target_pos`."""
        self.press_key("v", hold=0.08, delay=0.35)
        ang_v = math.atan2(boss1_pos[1] - cur_pos[1], boss1_pos[0] - cur_pos[0])
        ang_t = math.atan2(target_pos[1] - cur_pos[1], target_pos[0] - cur_pos[0])
        diff_rad = ((ang_t - ang_v + math.pi) % (2 * math.pi)) - math.pi
        diff_deg = math.degrees(diff_rad)
        px_per_deg = getattr(self, "cam_px_per_deg", 4.389)
        cam_sign = getattr(self, "cam_sign", -1)
        drag_px = diff_deg * px_per_deg * cam_sign
        self.log(f"-> [La Bàn V -> {wp_label}] pos={cur_pos} -> {target_pos} | góc={diff_deg:+.1f}° | kéo={drag_px:+.0f}px")
        self._coi_rotate_camera_dx(drag_px)

    def _coi_navigate_waypoints(self, waypoints, start_pos, max_seconds=32.0):
        """Tự lái bám từng Waypoint bằng La Bàn V + định vị Mini-map chống nhảy (radius=32px)."""
        cur_pos = start_pos
        t0 = time.time()

        for idx, wp in enumerate(waypoints):
            if time.time() - t0 >= max_seconds:
                break
            self.check_hotkeys()
            self._coi_aim_towards(cur_pos, wp, boss1_pos=(555, 168), wp_label=f"WP{idx+1}")

            seg_t0 = time.time()
            last_loc_ts = seg_t0
            last_move_ts = seg_t0
            prev_pos = cur_pos
            stuck_hits = 0

            pydirectinput.keyDown("w")
            try:
                while time.time() - t0 < max_seconds and time.time() - seg_t0 < 10.0:
                    self.check_hotkeys()
                    now = time.time()
                    if now - last_loc_ts < 0.40:
                        time.sleep(0.05)
                        continue
                    last_loc_ts = now

                    if self.is_cutscene_skip_open(threshold=0.65)[0]:
                        pydirectinput.keyUp("w")
                        self.press_key("p", hold=0.06, delay=0.25)
                        pydirectinput.keyDown("w")
                        continue

                    rev_open, rx, ry, r_sc = self.is_revive_popup_open(threshold=0.62)
                    if rev_open:
                        pydirectinput.keyUp("w")
                        self.log(f"-> [HỒI SINH CÕI] score={r_sc:.2f} -> Bấm Hồi Sinh Tại Chỗ!")
                        self.click(rx, ry, delay=1.2, move_wait=0.20, label="Hồi sinh tại chỗ")
                        pydirectinput.keyDown("w")
                        last_move_ts = time.time()
                        continue

                    pos, score = self._coi_localize_on_fullmap(cur_pos, search_radius=32)
                    if pos is not None and score >= 0.45:
                        step_d = math.hypot(pos[0] - prev_pos[0], pos[1] - prev_pos[1])
                        cur_pos = pos
                        dist_wp = math.hypot(wp[0] - cur_pos[0], wp[1] - cur_pos[1])
                        if dist_wp <= 28.0:
                            self.log(f"-> [MapNav] Đạt WP{idx+1} {wp} (pos={cur_pos}, score={score:.2f})!")
                            break
                        if step_d >= 3.5:
                            prev_pos = cur_pos
                            last_move_ts = now
                        elif (now - last_move_ts) >= 1.5 and stuck_hits < 2:
                            stuck_hits += 1
                            self.log(f"-> [MapNav Kẹt #{stuck_hits}] pos={cur_pos} -> Space + lách nhẹ!")
                            pydirectinput.keyUp("w")
                            self.press_key("space", hold=0.12, delay=0.12)
                            l_key = "a" if stuck_hits % 2 == 1 else "d"
                            pydirectinput.keyDown(l_key)
                            time.sleep(0.28)
                            pydirectinput.keyUp(l_key)
                            pydirectinput.keyDown("w")
                            last_move_ts = time.time()
            finally:
                pydirectinput.keyUp("w")
                time.sleep(0.05)
        return cur_pos

    def run_coi_smart_vision_test(self):
        """Lộ trình Cõi Mắt Thần mới (Định vị Mini-map lên Bản Đồ Lớn + Tự Lái Waypoint)."""
        self.log("\n=== [TEST CÕI MẮT THẦN (ĐỊNH VỊ BẢN ĐỒ 2D + WAYPOINT)] ===")
        if not self._matchmake_stage_with_reset("Cõi Mắt Thần", self.open_coi_hu_khong_team, match_btn="btn_ghep_cap_nhanh_khe"):
            return False
        if not self.wait_for_dungeon_entered(stage_label="Cõi Mắt Thần", min_wait=2.0, timeout=40.0, post_buffer=0.8):
            self.log("-> [Hủy lượt] Chưa vào được ải Cõi -> Thoát phòng chờ an toàn!")
            self._exit_match_lobby_safely()
            return False

        # Giai đoạn đầu (Đầu ải -> Jalm): GIỮ NGUYÊN 100% LỘ TRÌNH CŨ (rất ổn định)
        self.log("-> [Chặng 1/4 - Lộ Trình Cũ] Bật ván 3s -> Bay 4s -> Ngắt ván -> Đợi 5s -> Bay thẳng 7s tới Jalm...")
        self.activate_hoverboard(hold_seconds=3.0)
        self.fly_forward_hoverboard(seconds=4.0)
        self.press_key('shift', hold=0.1, delay=0.3)
        self._coi_smart_wait(5.0, label="Dọn quái bậc đầu")
        self.fly_straight_high_to_jalm(seconds=7.0)
        self.press_key("shift", hold=0.10, delay=0.25)

        pos_now, sc = self._coi_localize_on_fullmap((710, 340), search_radius=120)
        cur_pos = pos_now if pos_now is not None else (710, 340)
        self.log(f"-> [MapNav] Tại Jalm định vị được {cur_pos} (score={sc:.2f})")

        # Từ Jalm trở đi: La bàn V + Mini-map bám Cầu thang (645, 245) -> Bãi Quái 2 (555, 168)
        self.log("-> [Chặng 2/4 - Kiểu Mới] La bàn V + Mini-map: Jalm -> Cầu thang -> Bãi Quái 2...")
        cur_pos = self._coi_navigate_waypoints([(645, 245), (555, 168)], start_pos=cur_pos, max_seconds=25.0)
        self._coi_smart_wait(8.5, label="Dọn Bãi Quái 2")

        # Chặng 3: Bấm V căn hướng -> Bật ván bay qua 2 đá lơ lửng 2 vào Boss 1
        self.log("-> [Chặng 3/4] Căn hướng V -> Giữ Shift bật ván -> W+Space bay qua 2 đá lơ lửng vào Boss 1...")
        self.press_key("v", hold=0.08, delay=0.40)
        self.activate_hoverboard(hold_seconds=2.5)
        res = self._coi_smart_move(("w", "space"), 5.5, check_stuck=False, stop_on_cutscene=True, stop_on_quest="coi_quest_sau_trong")
        self.press_key("shift", hold=0.10, delay=0.25)

        # Chặng 4: Đợi Boss 1 xong (Mắt Thần xác nhận Sâu Trong Hư Không)
        if res != "quest":
            self.log("-> [Chặng 4/4] Tại Boss 1: Chờ Mắt Thần xác nhận [Sâu Trong Hư Không]...")
            self._coi_smart_wait(22.0, stop_on_quest="coi_quest_sau_trong", stop_on_cutscene=True, label="Đợi Boss 1 xong")

        # Sang Boss 2: Bay qua cổng xoáy xanh -> Trời Sập Hùng Mạnh -> Boss 2
        self.log("-> [Sang Boss 2] Giữ Shift bật ván -> Bay qua cổng xoáy xanh sang Boss 2 [Trời Sập Hùng Mạnh]...")
        self.press_key("v", hold=0.08, delay=0.35)
        self.activate_hoverboard(hold_seconds=2.5)
        res2 = self._coi_smart_move(("w",), 8.0, check_stuck=False, stop_on_quest="coi_quest_troi_sap", stop_on_cutscene=True)
        if res2 == "quest":
            self._coi_smart_move(("w", "d"), 0.8, check_stuck=False, stop_on_cutscene=True)
            self._coi_smart_move(("w",), 4.0, check_stuck=False, stop_on_cutscene=True)
        self.press_key("shift", hold=0.10, delay=0.25)

        return self.finish_coi_hu_khong_boss2_and_exit(wait_boss2_seconds=300.0, use_victory_detect=True)

    def move_from_boss1_to_boss2(
        self,
        sprint_seconds=10.0,
        wait_before_turn_seconds=3.0,
        turn_d_seconds=1.5,
        sprint_extra_seconds=5.0,
        wait_after_sprint_seconds=10.0,
        walk_to_center_seconds=2.0,
        wait_final_seconds=10.0,
        walk_final_seconds=1.5
    ):
        """
        Lộ trình sau khi xong Boss 1 sang Boss 2:
        0. Bấm Shift 2 lần trước khi di chuyển vào Boss 2
        1. Chạy 10.0s: 0-7s giữ W (tap nhẹ Shift) -> 7-8.75s giữ W+D (1.75s) -> 8.75-10s thả D giữ W (1.25s)
        2..8. Các bước dự phòng nếu chưa thấy [P Bỏ qua] (vẫn quét P liên tục để nhảy thẳng sang Bước 16).
        """
        self.check_hotkeys()
        self.force_foreground()

        last_p_chk = 0.0

        def _check_boss2_p():
            nonlocal last_p_chk
            now_s = time.time()
            if now_s - last_p_chk >= 0.40:
                last_p_chk = now_s
                if self.is_cutscene_skip_open(threshold=0.65)[0]:
                    self.release_movement_keys()
                    self.log("-> [Mắt Thần Cutscene Boss 2] Thấy [P Bỏ qua] -> Bấm P & chuyển thẳng sang Bước 16!")
                    self.press_key('p', hold=0.06, delay=0.25)
                    return True
            return False

        # 0. Giữ W rồi bấm Shift 4 lần liên tục, sau đó chạy tiếp chặng 10.0s sang Boss 2
        self.log("-> [Sau Boss 1] Giữ [W] + bấm [Shift] 4 lần liên tục trước khi chạy 10.0s sang Boss 2...")
        pydirectinput.keyDown("w")
        d_pressed = False
        d_released = False
        try:
            for _ in range(4):
                self.check_hotkeys()
                self.press_key("shift", hold=0.10, delay=0.22)

            # 1. Chặng 10s: 0-7s W (+ tap nhẹ Shift) -> 7-8.75s W+D (1.75s) -> 8.75-10s thả D vẫn giữ W
            self.log(f"-> [Sau Boss 1] Chạy {sprint_seconds:.1f}s (0-7s W + tap Shift -> 7-8.75s W+D -> 8.75-10s giữ W)...")
            time.sleep(0.10)
            pydirectinput.keyDown("shift")
            time.sleep(0.10)
            pydirectinput.keyUp("shift")
            t0 = time.time()
            while time.time() - t0 < sprint_seconds:
                self.check_hotkeys()
                elapsed = time.time() - t0
                if elapsed >= 7.0 and not d_pressed:
                    d_pressed = True
                    pydirectinput.keyDown("d")
                if elapsed >= 8.75 and not d_released:
                    d_released = True
                    pydirectinput.keyUp("d")
                if elapsed >= 6.0 and _check_boss2_p():
                    return True
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.1)

        # 2. Đợi 3s trước khi bẻ lái
        self.log(f"-> Dừng lại đợi {wait_before_turn_seconds:.1f}s trước khi bẻ lái...")
        t_w3 = time.time()
        while time.time() - t_w3 < wait_before_turn_seconds:
            self.check_hotkeys()
            if _check_boss2_p():
                return True
            time.sleep(0.2)

        # 3. Sử dụng phím D khoảng 1.5s để bẻ lái sang phải
        self.log(f"-> Sử dụng phím [D] ({turn_d_seconds:.1f}s) bẻ lái sang phải...")
        pydirectinput.keyDown("d")
        try:
            t_d = time.time()
            while time.time() - t_d < turn_d_seconds:
                self.check_hotkeys()
                if _check_boss2_p():
                    return True
                time.sleep(0.05)
        finally:
            pydirectinput.keyUp("d")
        time.sleep(0.1)

        # 4. Tiếp tục đi thẳng bằng W + Shift chạy nhanh thêm 5s
        self.log(f"-> Tiếp tục chạy nhanh [W + Shift] thẳng thêm {sprint_extra_seconds:.1f}s...")
        pydirectinput.keyDown("w")
        pydirectinput.keyDown("shift")
        try:
            t1 = time.time()
            while time.time() - t1 < sprint_extra_seconds:
                self.check_hotkeys()
                if _check_boss2_p():
                    return True
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.1)

        # 4b. Sau Bước 12: Đợi 1.0s rồi bấm Shift 1 lần
        self.log("-> [Sau Bước 12] Đợi 1.0s rồi bấm [Shift] 1 lần...")
        t_wait_12 = time.time()
        while time.time() - t_wait_12 < 1.0:
            self.check_hotkeys()
            if _check_boss2_p():
                return True
            time.sleep(0.05)
        self.press_key('shift', hold=0.1, delay=0.3)

        # 5. Bước 13: Dừng lại đợi 10s (sau 5.0s bấm nhẹ Shift 1 lần)
        self.log(f"-> [Bước 13] Dừng lại đợi {wait_after_sprint_seconds:.1f}s (sau 5.0s bấm nhẹ Shift)...")
        t_w10 = time.time()
        tapped_shift_13 = False
        while time.time() - t_w10 < wait_after_sprint_seconds:
            self.check_hotkeys()
            if (time.time() - t_w10) >= 5.0 and not tapped_shift_13:
                tapped_shift_13 = True
                self.log("-> [Bước 13 - Giây 5.0] Bấm nhẹ [Shift] 1 lần...")
                self.press_key('shift', hold=0.1, delay=0.15)
            if _check_boss2_p():
                return True
            time.sleep(0.25)

        # 6. Bắt đầu đi bộ thẳng vào giữa (giữ W ~2.0s)
        self.log(f"-> Bắt đầu đi bộ thẳng [W] vào giữa ({walk_to_center_seconds:.1f}s)...")
        pydirectinput.keyDown("w")
        try:
            t_walk = time.time()
            while time.time() - t_walk < walk_to_center_seconds:
                self.check_hotkeys()
                if _check_boss2_p():
                    return True
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.1)

        # 7. Đợi thêm 10s nữa
        self.log(f"-> Đã vào giữa: Dừng lại đợi thêm {wait_final_seconds:.1f}s nữa...")
        t_end = time.time()
        while time.time() - t_end < wait_final_seconds:
            self.check_hotkeys()
            if _check_boss2_p():
                return True
            time.sleep(0.25)

        # 8. Bước 15: Sau khi đi bộ bằng W và đợi 10s -> Tiếp tục đi thẳng bằng W thêm 1.5s nữa
        self.log(f"-> [Bước 15] Tiếp tục đi thẳng [W] thêm {walk_final_seconds:.1f}s nữa...")
        pydirectinput.keyDown("w")
        try:
            t_wfinal = time.time()
            while time.time() - t_wfinal < walk_final_seconds:
                self.check_hotkeys()
                if _check_boss2_p():
                    return True
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.2)

        self.log("[OK] Đã hoàn thành toàn bộ lộ trình di chuyển sang Boss 2!")
        return True

    def is_coi_victory_open(self, threshold=0.72):
        """Nhận diện bằng hình ảnh chữ [CHIẾN THẮNG] trên bảng kết thúc Cõi Hư Không."""
        tpl = self.templates.get("coi_chien_thang")
        if tpl is None:
            return False, 0.0
        bbox = (360, 140, 1020, 310)
        screen = self.capture_screen(bbox)
        if screen is None or screen.size == 0:
            return False, 0.0
        scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
        sh, sw = scr_gray.shape[:2]
        th, tw = tpl_gray.shape[:2]
        best = 0.0
        for sc in (0.90, 0.95, 1.00, 1.05, 1.10):
            nw = max(10, int(tw * sc))
            nh = max(8, int(th * sc))
            if nw >= sw or nh >= sh:
                continue
            rt = tpl_gray if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_gray, (nw, nh))
            res = cv2.matchTemplate(scr_gray, rt, cv2.TM_CCOEFF_NORMED)
            _, mx, _, _ = cv2.minMaxLoc(res)
            if mx > best:
                best = float(mx)
        return (best >= threshold), best

    def finish_coi_hu_khong_boss2_and_exit(self, wait_boss2_seconds=40.0, use_victory_detect=False, simple_w_3s=False):
        """
        Quy trình kết thúc sau bước 15:
        1. Di chuyển liên tục bằng W, A, D (20s đầu kèm tap Tab liên tục, tại giây 20 đi thẳng W 1.0s, bấm P định kỳ).
           Nếu bật `use_victory_detect`: quét chữ [CHIẾN THẮNG] mỗi 0.5s -> hễ thấy dừng ngay & bấm tắt bảng (683, 735).
        2. Chờ load màn hình 7s về Màn Hình Chính & kích hoạt Sảnh bằng Space + đóng popup.
        """
        self.check_hotkeys()
        self.force_foreground()

        # 1. Đứng yên, mỗi 10s giữ W 2.0s (nếu bật Mắt Thần sẽ dừng ngay khi thấy bảng CHIẾN THẮNG)
        mode_note = f"tối đa {wait_boss2_seconds:.0f}s, tự dừng khi thấy [CHIẾN THẮNG]" if use_victory_detect else f"{wait_boss2_seconds:.1f}s"
        self.log(f"-> [Bước 16] ({mode_note}): Đứng yên, cứ mỗi 10.0s bấm [W] di chuyển 2.0s...")
        t0 = time.time()
        last_w_time = time.time()
        last_scan_time = 0.0
        victory_seen = False
        try:
            while time.time() - t0 < wait_boss2_seconds:
                self.check_hotkeys()
                elapsed = time.time() - t0

                # Quét ảnh chữ [CHIẾN THẮNG] + tự Hồi Sinh + kiểm tra đã về Sảnh mỗi 0.5s khi bật Mắt Thần
                if use_victory_detect and (elapsed - last_scan_time) >= 0.5:
                    last_scan_time = elapsed
                    found_vic, vic_score = self.is_coi_victory_open(threshold=0.72)
                    if found_vic:
                        self.log(f"-> [OK] Đã phát hiện bảng [CHIẾN THẮNG] Cõi Hư Không sau {elapsed:.1f}s (score={vic_score:.2f})! Dừng ngay!")
                        victory_seen = True
                        break
                    rev_open, rx, ry, r_score = self.is_revive_popup_open(threshold=0.62)
                    if rev_open:
                        self.release_movement_keys()
                        self.log(f"-> [HỒI SINH] Phát hiện bị Boss đánh bại (score={r_score:.2f}) -> Bấm [HỒI SINH TẠI CHỖ] ({rx}, {ry})!")
                        self.click(rx, ry, delay=1.2, move_wait=0.20, label="Hồi sinh tại chỗ")
                        continue
                    if elapsed > 10.0:
                        ok_book, sc_book = self.is_so_tay_truong_thanh_open(threshold=0.68)
                        if ok_book:
                            self.release_movement_keys()
                            self.log(f"-> [!] Bị văng ra ngoài kèm [Sổ Tay Trưởng Thành] (score={sc_book:.2f}) -> Đóng bảng & chạy lại lượt!")
                            self.so_tay_detected_during_exit = True
                            self._close_so_tay_truong_thanh()
                            return True
                        if self.is_lobby_loaded(threshold=0.62)[0]:
                            self.log("-> [OK] Phát hiện phó bản Cõi đã tự đóng về Sảnh Chính!")
                            victory_seen = True
                            break

                w_interval = 3.0 if simple_w_3s else 10.0
                w_dur = 0.45 if simple_w_3s else 2.0
                if (time.time() - last_w_time) >= w_interval:
                    last_w_time = time.time()
                    if not simple_w_3s:
                        self.log("-> [Bước 16] Đã đủ 10.0s -> Giữ [W] di chuyển 2.0s...")
                    pydirectinput.keyDown("w")
                    t_w = time.time()
                    try:
                        while time.time() - t_w < w_dur:
                            self.check_hotkeys()
                            if use_victory_detect and self.is_coi_victory_open(threshold=0.72)[0]:
                                victory_seen = True
                                break
                            time.sleep(0.10)
                    finally:
                        pydirectinput.keyUp("w")
                    if victory_seen:
                        break
                time.sleep(0.20)
        finally:
            self.release_movement_keys()
            time.sleep(0.2)

        if use_victory_detect and victory_seen:
            self._sleep_hotkeys(0.8)
            self.log("-> Bấm 1 lần vào dòng [sau sẽ tự động đóng phó bản] (683, 735) thoát ải...")
            self.click(683, 735, delay=0.8, move_wait=0.20, label="Tắt bảng Chiến Thắng Cõi")
            still_open, _ = self.is_coi_victory_open(threshold=0.72)
            if still_open:
                self.log("-> Bảng Chiến Thắng vẫn còn -> Bấm thêm 1 lần (683, 735) đóng hẳn...")
                self.click(683, 735, delay=0.8, move_wait=0.20, label="Tắt hẳn bảng Chiến Thắng Cõi")
            self.wait_for_lobby_loaded(min_wait=3.0, timeout=22.0, stable_hits=2, post_buffer=1.2)
        elif use_victory_detect and not victory_seen:
            if self.is_so_tay_truong_thanh_open(threshold=0.68)[0]:
                self.log("-> [!] Hết giờ & phát hiện [Sổ Tay Trưởng Thành] -> Đóng bảng & chạy lại lượt!")
                self.so_tay_detected_during_exit = True
                self._close_so_tay_truong_thanh()
                return True
            self.log("-> [Cảnh báo] Hết giờ chờ [CHIẾN THẮNG] Cõi -> Thoát về Sảnh & chạy lại lượt này!")
            self.reload_current_char_to_lobby(use_smart_vision=True)
            return False
        else:
            # 2. Tap liên tục chuột vào khoảng giữa màn hình hơi xuống dưới (683, 520) để thoát ải
            self.log("-> Tap liên tục chuột vào vị trí giữa-dưới màn hình (683, 520) để thoát ải...")
            self.spam_click(683, 520, count=30, interval=0.08, label="Spam thoát ải Khe Nứt")
            time.sleep(0.5)

            # 3. Bước 18: Trong 7.0s chờ load màn hình thoát ải về Màn Hình Chính, tiếp tục tap chuột liên tục tại (683, 520)
            self.log("-> Chờ load về Màn Hình Chính: tiếp tục tap chuột liên tục trong 7.0s tại (683, 520)...")
            self.force_foreground()
            try:
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            except Exception:
                pass
            win32api.SetCursorPos((683, 520))
            pydirectinput.moveTo(683, 520)
            t_exit = time.time()
            while time.time() - t_exit < 7.0:
                self.check_hotkeys()
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                time.sleep(0.05)
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                time.sleep(0.15)

        self.force_foreground()
        self.press_key('space', hold=0.10, delay=0.40)
        self.check_and_close_popups()

        self.log("[OK] Đã hoàn thành toàn bộ ải Cõi Hư Không (Khe Nứt) và trở về Sảnh Chính an toàn!")
        return True

    def is_dungeon_reward_open(self, threshold=0.72):
        """
        Nhận diện bằng hình ảnh màn hình kết thúc ải / bảng nhận thưởng
        qua 3 dấu hiệu cố định: 'Thời gian lần này', 'Phần thưởng' & nút 'Tố cáo' (góc dưới phải).
        """
        checks = [
            ("reward_thoi_gian", (780, 275, 1000, 370)),
            ("reward_phan_thuong", (780, 405, 990, 500)),
            ("rank_to_cao", (1235, 640, 1365, 765)),
        ]
        for tpl_name, bbox in checks:
            tpl = self.templates.get(tpl_name)
            if tpl is None:
                continue
            screen = self.capture_screen(bbox)
            if screen is None or screen.size == 0:
                continue
            scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
            tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
            sh, sw = scr_gray.shape[:2]
            th, tw = tpl_gray.shape[:2]
            best = 0.0
            for sc in (0.90, 0.95, 1.00, 1.05, 1.10):
                nw = max(10, int(tw * sc))
                nh = max(8, int(th * sc))
                if nw >= sw or nh >= sh:
                    continue
                rt = tpl_gray if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_gray, (nw, nh))
                res = cv2.matchTemplate(scr_gray, rt, cv2.TM_CCOEFF_NORMED)
                _, mx, _, _ = cv2.minMaxLoc(res)
                if mx > best:
                    best = float(mx)
            if best >= (max(threshold, 0.78) if tpl_name == "rank_to_cao" else threshold):
                return True, best, tpl_name
        return False, 0.0, ""

    def wait_for_dungeon_reward_and_close(self, stage_label="Ải", press_p=True, timeout=300.0):
        """
        Chờ đến khi bảng nhận thưởng xuất hiện (bỏ giới hạn 60s ngắn -> tối đa 300s):
        - Nếu bị Boss đánh bại -> tự bấm [HỒI SINH TẠI CHỖ] và tiếp tục chờ.
        - Nếu vô tình hiện bảng cảnh báo mất thưởng ('warn') -> tự bấm [HỦY] (475, 505) ở lại đánh tiếp.
        - Nếu bảng thưởng đã tự đóng về Sảnh Chính -> tự nhận biết và kết thúc luôn.
        - Vừa thấy bảng thưởng -> tap 1 lần tại (1095, 735), đợi 1.0s rồi thoát về Sảnh.
        """
        self.log(f"-> [{stage_label}] Chờ tới khi hiện bảng nhận thưởng (tự Hồi Sinh nếu chết, tối đa {timeout:.0f}s)...")
        t_start = time.time()
        last_p = 0.0
        reward_seen = False
        already_in_lobby = False
        use_auto_skill = getattr(self, "auto_skill_cp_nt", False) and stage_label in ("Chinh Phạt", "Ngục Tối")
        skill_seq = ("e", "e", "1", "1", "2", "2", "3", "3", "4", "4")
        skill_idx = 0
        last_skill_t = 0.0
        if use_auto_skill:
            if press_p:
                self.press_key('p', hold=0.08, delay=0.50)
                last_p = time.time()
            self.log(f"-> [{stage_label}] Bật Tự Đánh Boss: Bấm [Tab] khóa mục tiêu -> Combo E,E,1,1,2,2,3,3,4,4 (cách nhau 2.0s)...")
            self.press_key('tab', hold=0.08, delay=0.25)

        while time.time() - t_start < timeout:
            self.check_hotkeys()
            found, score, matched = self.is_dungeon_reward_open(threshold=0.66)
            if not found:
                ok_tg, sc_tg = self._match_gray_multiscale("reward_thoi_gian", (450, 180, 1150, 620), threshold=0.62)
                ok_pt, sc_pt = self._match_gray_multiscale("reward_phan_thuong", (450, 180, 1150, 620), threshold=0.62)
                if ok_tg or ok_pt:
                    found = True
                    score = max(sc_tg, sc_pt)
                    matched = "reward_wide"
            if found:
                elapsed = time.time() - t_start
                self.log(f"-> [OK] Đã phát hiện bảng nhận thưởng {stage_label} sau {elapsed:.1f}s ({matched}, score={score:.2f})!")
                reward_seen = True
                break

            # Tự động Hồi Sinh nếu nhân vật bị Boss đánh bại
            rev_open, rx, ry, r_score = self.is_revive_popup_open(threshold=0.62)
            if rev_open:
                self.log(f"-> [HỒI SINH] Nhân vật bị Boss đánh bại (score={r_score:.2f}) -> Bấm [HỒI SINH TẠI CHỖ] ({rx}, {ry}) & tiếp tục chờ!")
                self.click(rx, ry, delay=1.2, move_wait=0.20, label="Hồi sinh tại chỗ")
                last_skill_t = time.time()
                continue

            # Nếu vô tình hiện bảng cảnh báo thoát giữa chừng ('sẽ mất thưởng đã rơi') -> bấm HỦY ngay!
            popup_kind, p_score = self.classify_exit_popup()
            if popup_kind == "warn":
                self.log(f"-> [CHỐNG THOÁT NON] Đang đánh Boss mà hiện cảnh báo mất thưởng (score={p_score:.2f}) -> Bấm HỦY (475, 525)!")
                self.click(475, 525, delay=0.8, move_wait=0.20, label="Hủy thoát non")
                continue

            # Nếu game đã tự đóng bảng thưởng về Sảnh Chính -> kết thúc luôn
            if (time.time() - t_start) > 3.5 and self.is_lobby_loaded(threshold=0.62)[0]:
                self.log(f"-> [OK] Phát hiện {stage_label} đã tự đóng bảng thưởng về Sảnh Chính!")
                already_in_lobby = True
                break

            if press_p and (time.time() - last_p) >= 1.0:
                self.press_key('p', hold=0.05, delay=0.08)
                last_p = time.time()
            if use_auto_skill and (time.time() - last_skill_t) >= 2.0:
                sk = skill_seq[skill_idx % len(skill_seq)]
                skill_idx += 1
                self.press_key(sk, hold=0.08, delay=0.08)
                last_skill_t = time.time()
            self._sleep_hotkeys(0.35)

        if already_in_lobby:
            return

        if reward_seen:
            self._sleep_hotkeys(0.8)
            self.log("-> Bấm lần 1 vào vị trí tắt bảng thưởng (1095, 735)...")
            self.click(1095, 735, delay=0.2, move_wait=0.20, label="Tắt bảng thưởng (lần 1)")
            self.log("-> Chờ 2.0s rồi bấm tiếp lần 2 vào (1095, 735) trước khi thoát ải...")
            self._sleep_hotkeys(2.0)
            self.click(1095, 735, delay=0.8, move_wait=0.20, label="Tắt bảng thưởng (lần 2)")
            self.log("-> Đợi 1.0s ổn định rồi thoát về Sảnh...")
            self._sleep_hotkeys(1.0)
        else:
            self.log(f"[!] Hết {timeout:.0f}s chưa thấy bảng thưởng {stage_label} -> Click dự phòng (1095, 735) x2 rồi thoát về Sảnh...")
            self.click(1095, 735, delay=0.8, move_wait=0.20, label="Dự phòng tắt thưởng")
            self.click(1095, 735, delay=0.8, move_wait=0.20, label="Dự phòng tắt thưởng 2")
            self._sleep_hotkeys(1.0)

    # --------------------------------------------------------------------------
    # ĐI ẢI CHINH PHẠT (QUY TRÌNH ĐẦY ĐỦ FULL MẮT THẦN)
    # --------------------------------------------------------------------------
    def run_chinh_phat_once(self, use_reward_detect=True):
        mode_tag = " [FULL MẮT THẦN]" if use_reward_detect else ""
        self.log(f"\n=== [ĐI ẢI CHINH PHẠT{mode_tag}] ===")
        if not self._matchmake_stage_with_reset(
            "Chinh Phạt",
            self._open_chinh_phat_team,
            require_4_bots=getattr(self, "filter_bots_cp_nt", False),
        ):
            return False

        if use_reward_detect:
            if not self.wait_for_dungeon_entered(stage_label="Chinh Phạt", min_wait=2.0, timeout=40.0, post_buffer=0.6):
                self.log("-> [Hủy lượt] Chưa vào được ải Chinh Phạt (có thể có người từ chối / hủy ghép) -> Thoát phòng chờ & giữ nguyên lượt!")
                self._exit_match_lobby_safely()
                return False
        else:
            self.log("-> Đang load vào ải Chinh Phạt (chờ 5.0s & bấm P skip cutscene)...")
            time.sleep(5.0)
            # Bấm P liên tục bỏ qua cutscene mở màn sớm
            for _ in range(8):
                self.check_hotkeys()
                self.press_key('p', hold=0.07, delay=0.15)

        # Di chuyển thẳng 2.0s -> nhấp D nhẹ 0.22s (vào vòng sáng lệch phải) -> đi thẳng tiếp 4.0s (kèm bấm P skip cutscene)
        self.log("-> Đang trong ải: Đi thẳng W 2.0s -> bấm D nhẹ (0.22s) -> đi thẳng W 4.0s (kèm P)...")
        self.move_forward_continuous(seconds=2.0, press_p_interval=0.75)
        self.press_key('d', hold=0.22, delay=0.05)
        self.move_forward_continuous(seconds=4.0, press_p_interval=0.75)

        if use_reward_detect:
            self.wait_for_dungeon_reward_and_close(stage_label="Chinh Phạt", press_p=True, timeout=300.0)
        else:
            # Kéo dài thời gian chờ đồng đội / Bot hạ Boss dứt điểm (chờ 30s)
            self.log("-> Đang trong ải: Dừng chạy, chờ đồng đội / Bot hạ gục Boss (30s)...")
            for _ in range(30):
                self.check_hotkeys()
                self.press_key('p', hold=0.05, delay=0.10)
                time.sleep(0.9)

            self.log("-> Spam click tắt bảng phần thưởng / Rank S nhanh dứt khoát...")
            self.spam_click(683, 720, count=25, interval=0.07, label="Spam tắt thưởng/Rank S")
            self.log("-> Đợi thêm 6.0s ổn định rồi mới bấm ESC thoát ải...")
            self._sleep_hotkeys(6.0)

        self.reload_current_char_to_lobby(use_smart_vision=use_reward_detect)
        return True

    # --------------------------------------------------------------------------
    # ĐI ẢI NGỤC TỐI (QUY TRÌNH ĐẦY ĐỦ FULL MẮT THẦN)
    # --------------------------------------------------------------------------
    def run_nguc_toi_once(self, use_reward_detect=True):
        mode_tag = " [FULL MẮT THẦN]" if use_reward_detect else ""
        self.log(f"\n=== [ĐI ẢI NGỤC TỐI{mode_tag}] ===")
        if not self._matchmake_stage_with_reset(
            "Ngục Tối",
            self._open_nguc_toi_team,
            require_4_bots=getattr(self, "filter_bots_cp_nt", False),
        ):
            return False

        if use_reward_detect:
            if not self.wait_for_dungeon_entered(stage_label="Ngục Tối", min_wait=2.0, timeout=40.0, post_buffer=0.6):
                self.log("-> [Hủy lượt] Chưa vào được ải Ngục Tối (có thể có người từ chối / hủy ghép) -> Thoát phòng chờ & giữ nguyên lượt!")
                self._exit_match_lobby_safely()
                return False
        else:
            self.log("-> Đang load vào ải Ngục Tối (chờ 9.0s ổn định màn hình)...")
            time.sleep(9.0)

        # Di chuyển W tới trước 2.5s rồi chờ đồng đội / Bot hạ Boss (giữ nguyên gốc)
        self.move_forward(seconds=2.5)

        if use_reward_detect:
            self.wait_for_dungeon_reward_and_close(stage_label="Ngục Tối", press_p=False, timeout=300.0)
        else:
            self.log("-> Đang trong ải: Kéo dài thời gian chờ đồng đội / Bot hạ gục Boss (32s)...")
            for _ in range(32):
                self.check_hotkeys()
                time.sleep(1.0)

            self.log("-> Spam click tắt bảng phần thưởng nhanh dứt khoát...")
            self.spam_click(683, 720, count=25, interval=0.07, label="Spam tắt thưởng Ngục")
            time.sleep(1.0)

        self.reload_current_char_to_lobby(use_smart_vision=use_reward_detect)
        return True

    # --------------------------------------------------------------------------
    # CÀY CLONE VÀNG: THÁNH ĐƯỜNG BĂNG -> ĐẠI TẾ ÁC HÓA (MẮT THẦN CỘT LỬA + THỦY TINH)
    # --------------------------------------------------------------------------
    def is_cam_ung_f_open(self, threshold=0.68):
        """Nhận diện nút [Cảm Ứng / F] tại cột lửa giải băng."""
        return self._match_white_mask_template("btn_cam_ung_f", (760, 420, 970, 620), threshold=threshold)

    def _match_gray_multiscale(self, tpl_name, bbox, threshold=0.65):
        """So khớp Grayscale đa tỉ lệ (0.90..1.10) trong vùng bbox."""
        tpl = self.templates.get(tpl_name)
        if tpl is None:
            return False, 0.0
        screen = self.capture_screen(bbox)
        if screen is None or screen.size == 0:
            return False, 0.0
        scr_g = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        tpl_g = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY) if tpl.ndim == 3 else tpl
        sh, sw = scr_g.shape[:2]
        th, tw = tpl_g.shape[:2]
        best = 0.0
        for sc in (0.90, 0.95, 1.00, 1.05, 1.10):
            nw, nh = max(8, int(tw * sc)), max(8, int(th * sc))
            if nw >= sw or nh >= sh:
                continue
            rt = tpl_g if abs(sc - 1.0) < 1e-3 else cv2.resize(tpl_g, (nw, nh))
            _, mx, _, _ = cv2.minMaxLoc(cv2.matchTemplate(scr_g, rt, cv2.TM_CCOEFF_NORMED))
            if mx > best:
                best = float(mx)
        return best >= threshold, best

    def is_crystal_pillar_open(self, threshold=0.65):
        """Nhận diện menu Cột Thủy Tinh (Khiêu chiến lại [E] / Tiếp tục [F] / Thoát Phó Bản [C]) chống che khuất."""
        wm_thoat, sc1 = self._match_white_mask_template("thuy_tinh_thoat_pho_ban", (700, 340, 1160, 600), threshold=max(0.60, threshold - 0.05))
        if wm_thoat:
            return True, sc1
        gr_thoat, sc2 = self._match_gray_multiscale("thuy_tinh_thoat_pho_ban", (700, 340, 1160, 600), threshold=threshold)
        if gr_thoat:
            return True, sc2
        gr_kcl, sc3 = self._match_gray_multiscale("thuy_tinh_khieu_chien_lai", (700, 180, 1160, 420), threshold=threshold)
        if gr_kcl:
            return True, sc3
        wm_kcl, sc4 = self._match_white_mask_template("thuy_tinh_khieu_chien_lai", (700, 180, 1160, 420), threshold=max(0.60, threshold - 0.05))
        if wm_kcl:
            return True, sc4
        return False, max(sc1, sc2, sc3, sc4)

    def _sprint_until_cam_ung_f(self, max_seconds=3.5, label="Chạy tới cột lửa", steer_at=None, shift_delay=0.12):
        """Giữ W rồi nhấp nhẹ Shift (theo `shift_delay` giây hoặc danh sách mốc giây) chạy tới cột lửa; dừng ngay nếu thấy [Cảm Ứng F]."""
        self.check_hotkeys()
        self.force_foreground()
        shift_times = list(shift_delay) if isinstance(shift_delay, (tuple, list)) else [shift_delay]
        shift_done = [False] * len(shift_times)
        self.log(f"-> [{label}] Đi [W] (nhấp [Shift] tại {shift_times}s, tối đa {max_seconds:.1f}s, tự dừng khi thấy [Cảm Ứng F])...")
        pydirectinput.keyDown("w")
        t0 = time.time()
        last_scan = 0.0
        steered = False
        try:
            while time.time() - t0 < max_seconds:
                self.check_hotkeys()
                now = time.time()
                elapsed = now - t0
                for idx_s, sd in enumerate(shift_times):
                    if not shift_done[idx_s] and elapsed >= sd:
                        shift_done[idx_s] = True
                        pydirectinput.keyDown("shift")
                        time.sleep(0.10)
                        pydirectinput.keyUp("shift")
                if steer_at and not steered and elapsed >= steer_at[0]:
                    steered = True
                    _, s_key, s_dur = steer_at
                    pydirectinput.keyDown(s_key)
                    time.sleep(s_dur)
                    pydirectinput.keyUp(s_key)
                if now - last_scan >= 0.28:
                    last_scan = now
                    ok_f, sc_f = self.is_cam_ung_f_open(threshold=0.68)
                    if ok_f:
                        self.log(f"-> [Mắt Thần Cột Lửa] Phát hiện [Cảm Ứng F] (score={sc_f:.2f}) sau {elapsed:.1f}s -> Dừng chạy!")
                        break
                time.sleep(0.05)
        finally:
            self.release_movement_keys()
            time.sleep(0.12)

    def _run_dai_te_ac_hoa_dungeon_core(self, attack_boss=True, use_crystal_rechallenge=False):
        """
        Luồng đánh bên trong ải Đại Tế Ác Hóa (dùng chung cho mục 12 & mục 13):
        - Chạy 1 mạch W 30.0s tới Boss (bấm V, Shift & Space liên tục).
        - Nếu `attack_boss=True` (mục 13 LDPlayer): tiếp tục giữ W + tap Shift + tap V liên tục, cứ mỗi 5.0s bấm Tab + combo 1,2,3,4,5,E.
        - Nếu `attack_boss=False` (mục 12 với Bot): bấm Tab + chỉ bấm V liên tục chờ Bot dọn Boss.
        - Phát hiện Bảng Thưởng (>= 0.70) -> Tắt (1095, 735) x2 (2.0s/nhịp).
        - Nếu `use_crystal_rechallenge=True`: bấm V + đi thẳng W tới Cột Thủy Tinh -> bấm E (Khiêu chiến lại) -> Xác nhận (880, 525).
        Trả về: "ok", "rechallenge", "so_tay", hoặc "timeout".
        """
        self.log("-> Chạy 1 mạch [W] 30.0s tới Boss (bấm [V], [Shift] & [Space] liên tục)...")
        self.force_foreground()
        pydirectinput.keyDown("w")
        t_run_boss = time.time()
        try:
            while time.time() - t_run_boss < 30.0:
                self.check_hotkeys()
                self.press_key("shift", hold=0.06, delay=0.06)
                self.press_key("space", hold=0.06, delay=0.06)
                self.press_key("v", hold=0.06, delay=0.20)
        finally:
            self.release_movement_keys()
            time.sleep(0.15)

        if attack_boss:
            self.log("-> [Boss Đại Tế] Vừa chạy [W + tap Shift + tap V] liên tục, cứ mỗi 5.0s bấm [Tab] + combo 1,2,3,4,5,E...")
        else:
            self.press_key("tab", hold=0.08, delay=0.15)
            self.log("-> [Boss Đại Tế - Mục 12] Bấm [Tab] khóa mục tiêu (không dùng kỹ năng) -> Chỉ bấm [V] liên tục chờ Bot dọn Boss...")

        t_wait = time.time()
        last_combo_ts = 0.0
        reward_closed = False
        already_in_lobby = False
        saw_so_tay = False
        w_held = False
        try:
            while self.is_running:
                self.check_hotkeys()
                found_rew, sc_rew, matched_rew = self.is_dungeon_reward_open(threshold=0.70)
                if not found_rew:
                    ok_tg, sc_tg = self._match_gray_multiscale("reward_thoi_gian", (450, 180, 1150, 620), threshold=0.70)
                    ok_pt, sc_pt = self._match_gray_multiscale("reward_phan_thuong", (450, 180, 1150, 620), threshold=0.70)
                    if ok_tg or ok_pt:
                        found_rew = True
                        sc_rew = max(sc_tg, sc_pt)
                        matched_rew = "reward_wide"
                if found_rew:
                    if w_held:
                        pydirectinput.keyUp("w")
                        w_held = False
                    self.release_movement_keys()
                    self.log(f"-> [OK] Phát hiện Bảng Thưởng ({matched_rew}, score={sc_rew:.2f}) -> Ngừng combo & Tắt từ từ (1095, 735) x2...")
                    self.click(1095, 735, delay=2.0, move_wait=0.25, label="Tắt bảng thưởng (lần 1)")
                    self.click(1095, 735, delay=2.0, move_wait=0.25, label="Tap lại bảng thưởng (lần 2)")
                    reward_closed = True
                    break

                rev_open, rx, ry, r_sc = self.is_revive_popup_open(threshold=0.62)
                if rev_open:
                    if w_held:
                        pydirectinput.keyUp("w")
                        w_held = False
                    self.release_movement_keys()
                    self.log(f"-> [HỒI SINH] Bị Boss đánh bại (score={r_sc:.2f}) -> Bấm [HỒI SINH TẠI CHỖ] ({rx}, {ry})!")
                    self.click(rx, ry, delay=1.2, move_wait=0.20, label="Hồi sinh tại chỗ")
                    continue

                if (time.time() - t_wait) > 5.0:
                    ok_book_loop, sc_book_loop = self.is_so_tay_truong_thanh_open(threshold=0.68)
                    if ok_book_loop:
                        if w_held:
                            pydirectinput.keyUp("w")
                            w_held = False
                        self.release_movement_keys()
                        self.log(f"-> [!] Bị văng ra ngoài kèm [Sổ Tay Trưởng Thành] (score={sc_book_loop:.2f}) -> Bấm [ESC] + [X] & chạy lại lượt!")
                        self.so_tay_detected_during_exit = True
                        self._close_so_tay_truong_thanh()
                        saw_so_tay = True
                        already_in_lobby = True
                        break

                if (time.time() - t_wait) > 10.0 and self.is_lobby_loaded(threshold=0.62)[0]:
                    if w_held:
                        pydirectinput.keyUp("w")
                        w_held = False
                    self.release_movement_keys()
                    self.log("-> [OK] Đã tự về Sảnh Chính!")
                    already_in_lobby = True
                    break

                if attack_boss:
                    now_t = time.time()
                    if now_t - last_combo_ts >= 5.0:
                        if w_held:
                            pydirectinput.keyUp("w")
                            w_held = False
                        self.press_key("tab", hold=0.06, delay=0.10)
                        for sk in ("1", "2", "3", "4", "5", "e"):
                            self.check_hotkeys()
                            self.press_key(sk, hold=0.05, delay=0.08)
                        last_combo_ts = time.time()
                    if not w_held:
                        pydirectinput.keyDown("w")
                        w_held = True
                    self.press_key("shift", hold=0.06, delay=0.08)
                    self.press_key("v", hold=0.06, delay=0.18)
                else:
                    self.press_key("v", hold=0.05, delay=0.35)
        finally:
            if w_held:
                pydirectinput.keyUp("w")
            self.release_movement_keys()

        if reward_closed:
            if use_crystal_rechallenge:
                if self._walk_to_crystal_pillar(max_seconds=12.0):
                    self.log("-> [Cột Thủy Tinh] Bấm [E] (Khiêu chiến lại) -> XÁC NHẬN (880, 525)...")
                    self.press_key("e", hold=0.12, delay=0.8)
                    self.click(880, 525, delay=0.8, move_wait=0.20, label="Xác nhận khiêu chiến lại")
                    return "rechallenge"
                self.log("-> [Fallback] Không thấy Cột Thủy Tinh sau 12s -> Thoát về Sảnh mở lại lượt sau!")
            self.reload_current_char_to_lobby(use_smart_vision=True)
            return "ok"
        if saw_so_tay:
            return "so_tay"
        if already_in_lobby:
            return "ok"
        self.log("-> [Cảnh báo] Đã dừng hoặc thoát khỏi vòng chờ -> Thoát về Sảnh!")
        self.reload_current_char_to_lobby(use_smart_vision=True)
        self._sleep_hotkeys(1.0)
        return "timeout"

    def run_cay_clone_vang_once(self):
        """Quy trình 1 lượt Đại Tế Ác Hóa (mục 12 Daily - chạy giống luồng Cày Clone Vàng + LDPlayer)."""
        self.log("\n=== [CÀY CLONE VÀNG: ĐẠI TẾ ÁC HÓA (CHẠY THẲNG BOSS)] ===")
        if not self._matchmake_stage_with_reset(
            "Đại Tế Ác Hóa",
            self._open_dai_te_ac_hoa_team,
            match_btn="btn_ghep_cap_nhanh",
            require_4_bots=getattr(self, "filter_bots_cp_nt", False),
        ):
            return False

        if not self.wait_for_dungeon_entered(stage_label="Đại Tế Ác Hóa", min_wait=1.5, timeout=40.0, post_buffer=0.5):
            self.log("-> [Hủy lượt] Chưa vào được ải Đại Tế Ác Hóa -> Thoát phòng chờ an toàn!")
            self._exit_match_lobby_safely()
            return False

        res = self._run_dai_te_ac_hoa_dungeon_core(attack_boss=False)
        return res != "timeout"

    # --------------------------------------------------------------------------
    # CÀY CLONE VÀNG + KÉO 1-3 TAB LDPLAYER (ADB NGẦM + KHIÊU CHIẾN LẠI CỘT THỦY TINH)
    # --------------------------------------------------------------------------
    def _find_ld_adb_exe(self):
        """Tự tìm đường dẫn adb.exe của LDPlayer trên máy."""
        import subprocess
        candidates = [
            r"Q:\LDPlayer\LDPlayer14\adb.exe",
            r"C:\LDPlayer\LDPlayer9\adb.exe",
            r"C:\LDPlayer\LDPlayer4.0\adb.exe",
            r"D:\LDPlayer\LDPlayer9\adb.exe",
            r"E:\LDPlayer\LDPlayer9\adb.exe",
        ]
        try:
            for proc in psutil.process_iter(["name", "exe"]):
                if (proc.info.get("name") or "").lower() in ("dnplayer.exe", "ldplayer.exe"):
                    exe_p = proc.info.get("exe")
                    if exe_p:
                        cand = os.path.join(os.path.dirname(exe_p), "adb.exe")
                        if os.path.isfile(cand):
                            return cand
        except Exception:
            pass
        for drive in ("Q", "C", "D", "E"):
            base = f"{drive}:\\LDPlayer"
            if os.path.isdir(base):
                try:
                    for sub in os.listdir(base):
                        cand = os.path.join(base, sub, "adb.exe")
                        if os.path.isfile(cand) and cand not in candidates:
                            candidates.insert(0, cand)
                except Exception:
                    pass
        for c in candidates:
            if os.path.isfile(c):
                return c
        return "adb"

    def _get_ld_devices(self, adb_exe, limit=3):
        """Lấy danh sách serial các tab LDPlayer đang online qua ADB."""
        import subprocess
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        try:
            res = subprocess.run(
                [adb_exe, "devices"],
                capture_output=True, text=True, timeout=6, creationflags=flags
            )
            devs = []
            for line in (res.stdout or "").splitlines():
                parts = line.strip().split()
                if len(parts) >= 2 and parts[1] == "device":
                    devs.append(parts[0])
            return devs[:max(1, limit)]
        except Exception:
            return []

    def _adb_screencap_bgr(self, adb_exe, serial):
        """Chụp màn hình ngầm 1 tab LDPlayer trong RAM (không chiếm chuột PC)."""
        import subprocess
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        try:
            res = subprocess.run(
                [adb_exe, "-s", serial, "exec-out", "screencap", "-p"],
                capture_output=True, timeout=5, creationflags=flags
            )
            if res.returncode != 0 or not res.stdout:
                return None
            arr = np.frombuffer(res.stdout, dtype=np.uint8)
            return cv2.imdecode(arr, cv2.IMREAD_COLOR)
        except Exception:
            return None

    def _adb_tap(self, adb_exe, serial, x, y):
        """Gửi lệnh tap ngầm vào tọa độ (x, y) trên tab LDPlayer."""
        import subprocess
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        try:
            subprocess.run(
                [adb_exe, "-s", serial, "shell", "input", "tap", str(int(x)), str(int(y))],
                capture_output=True, timeout=4, creationflags=flags
            )
            return True
        except Exception:
            return False

    def _ldplayer_auto_ready_loop(self, stop_event, ld_count=1):
        """Luồng nền quét tất cả tab LDPlayer đang online: thấy bảng CHUẨN BỊ là bấm CHUẨN BỊ ngầm."""
        adb_exe = self._find_ld_adb_exe()
        devs = self._get_ld_devices(adb_exe, limit=10)
        self.log(f"-> [ADB LDPlayer] Khởi động luồng ngầm ({adb_exe}) | Đang thấy {len(devs)} tab online (cấu hình {ld_count}): {devs}")
        if not devs:
            self.log("[!] Chưa thấy tab LDPlayer nào qua ADB -> Hãy vào Settings -> Other settings -> bật 'ADB debugging: Open local connection' trên LDPlayer!")
        last_tap_ts = {}
        last_scan_devs = time.time()
        while self.is_running and not stop_event.is_set():
            if time.time() - last_scan_devs >= 4.0:
                devs = self._get_ld_devices(adb_exe, limit=10)
                last_scan_devs = time.time()
            for ser in devs:
                if not self.is_running or stop_event.is_set():
                    break
                if time.time() - last_tap_ts.get(ser, 0.0) < 2.5:
                    continue
                frame = self._adb_screencap_bgr(adb_exe, ser)
                if frame is None or frame.size == 0:
                    continue
                if self.is_match_popup_open(frame):
                    fh, fw = frame.shape[:2]
                    tx = int(866 * fw / 1366)
                    ty = int(615 * fh / 768)
                    self._adb_tap(adb_exe, ser, tx, ty)
                    last_tap_ts[ser] = time.time()
                    self.log(f"-> [ADB LDPlayer {ser}] Phát hiện bảng CHUẨN BỊ -> Tap ngầm ({tx}, {ty})!")
            stop_event.wait(0.85)

    def _cast_skill_combo(self, keys=("1", "2", "3", "4", "5"), step_delay=0.45, post_wait=3.0):
        """Bấm tuần tự bộ kỹ năng rồi đợi vài giây."""
        for k in keys:
            self.check_hotkeys()
            self.press_key(k, hold=0.08, delay=step_delay)
        if post_wait > 0:
            self._sleep_hotkeys(post_wait)

    def run_cay_clone_vang_ld_session(self, total_turns=1, ld_count=1):
        """
        Chạy chuỗi `total_turns` lượt Đại Tế Ác Hóa kéo `ld_count` tab LDPlayer:
        - Mỗi lượt: Mở Đại Tế Ác Hóa (Ghép Định Hướng) -> KHIÊU CHIẾN (1215, 721) -> PC & LDPlayer cùng bấm Chuẩn Bị.
        - Trong ải: Bãi 1 (F + 1,1,2,2), Bãi 2 (F + 3,3,4,4,5,5), Boss (Tab + E, E + spam 1..4).
        - Xong Boss: Tắt Bảng Thưởng / Rank -> Thoát về Sảnh Chính (reload_current_char_to_lobby) rồi lặp lại lượt tiếp theo.
        """
        total_turns = max(1, int(total_turns))
        ld_count = max(1, min(3, int(ld_count)))
        self.log(f"\n=== [CÀY CLONE VÀNG + LDPLAYER ({total_turns} lượt | {ld_count} tab LD)] ===")

        stop_ld = threading.Event()
        ld_thread = threading.Thread(target=self._ldplayer_auto_ready_loop, args=(stop_ld, ld_count), daemon=True)
        ld_thread.start()

        try:
            completed = 0
            book_retries = 0
            need_open_from_lobby = True
            while completed < total_turns and self.is_running:
                turn_idx = completed + 1
                self.check_hotkeys()
                self.so_tay_detected_during_exit = False
                self.log(f"\n--- [ĐẠI TẾ ÁC HÓA + LDPLAYER: LƯỢT {turn_idx}/{total_turns}] ---")

                entered = False
                if not need_open_from_lobby:
                    self.log(f"-> [Lượt {turn_idx}/{total_turns}] Vào thẳng từ [Khiêu chiến lại] Cột Thủy Tinh...")
                    self.handle_ready_after_matchmaking(require_4_bots=False)
                    if self.wait_for_dungeon_entered(
                        stage_label=f"Đại Tế Ác Hóa (Lượt {turn_idx}/{total_turns})",
                        min_wait=1.5, timeout=45.0, post_buffer=0.5
                    ):
                        entered = True
                    else:
                        self.log("-> [Fallback] Không vào được từ Cột Thủy Tinh (hết lượt đi lại?) -> Thoát về Sảnh mở lại!")
                        self.reload_current_char_to_lobby(use_smart_vision=True)
                        need_open_from_lobby = True

                if not entered:
                    for enter_try in range(1, 4):
                        self.check_hotkeys()
                        self.log(f"-> [Lượt {turn_idx}/{total_turns}] Mở Đại Tế Ác Hóa (lần {enter_try}/3) -> Bấm [KHIÊU CHIẾN] (1255, 721)...")
                        self._open_dai_te_ac_hoa_team()
                        self._sleep_hotkeys(0.8)
                        self.click_coord("btn_khieu_chien_dinh_huong", delay=1.0, move_wait=0.22)
                        if not self.handle_ready_after_matchmaking(require_4_bots=False):
                            self.log("-> [Thử bấm lại] Chưa thấy bảng Chuẩn Bị -> Bấm lại [KHIÊU CHIẾN] (1255, 721)...")
                            self.click_coord("btn_khieu_chien_dinh_huong", delay=1.0, move_wait=0.22)
                            self.handle_ready_after_matchmaking(require_4_bots=False)

                        if self.wait_for_dungeon_entered(
                            stage_label=f"Đại Tế Ác Hóa (Lượt {turn_idx}/{total_turns})",
                            min_wait=1.5, timeout=45.0, post_buffer=0.5
                        ):
                            entered = True
                            break
                        self.log(f"-> [Thử lại {enter_try}/3] Chưa vào được ải Đại Tế Ác Hóa -> Thoát về sảnh & mở lại...")
                        self._exit_match_lobby_safely()
                        self._sleep_hotkeys(1.2)

                if not entered:
                    self.log("-> [Hủy lượt] Đã thử 3 lần chưa vào được ải Đại Tế Ác Hóa -> Dừng!")
                    return False

                res = self._run_dai_te_ac_hoa_dungeon_core(
                    attack_boss=True,
                    use_crystal_rechallenge=(turn_idx < total_turns),
                )
                if res == "rechallenge":
                    need_open_from_lobby = False
                    completed += 1
                    book_retries = 0
                    continue
                need_open_from_lobby = True
                if res == "timeout":
                    continue

                self._sleep_hotkeys(0.4)
                ok_book, sc_book = self.is_so_tay_truong_thanh_open(threshold=0.68)
                saw_book = ok_book or self.so_tay_detected_during_exit
                self.so_tay_detected_during_exit = False
                if saw_book:
                    if ok_book:
                        self._close_so_tay_truong_thanh()
                    if book_retries < 2:
                        book_retries += 1
                        self.log(
                            f"-> [!] Phát hiện [Sổ Tay Trưởng Thành] (score={sc_book:.2f}) -> "
                            f"Lượt {turn_idx}/{total_turns} chưa xong, chạy lại lượt này (lần {book_retries}/2)!"
                        )
                        continue
                    self.log(
                        f"-> [!] Đã thử lại {book_retries} lần cho lượt {turn_idx}/{total_turns} nhưng vẫn hiện [Sổ Tay Trưởng Thành] -> Bỏ qua để tránh kẹt!"
                    )
                completed += 1
                book_retries = 0
            return True
        finally:
            stop_ld.set()
            ld_thread.join(timeout=2.0)

    def is_ngoai_o_tokkri_quest_active(self, threshold=0.60):
        """Nhận diện dòng nhiệm vụ [Thăm Dò Thảo Nguyên / Doanh Trại của Tokkri] bên trái."""
        tpl = self.templates.get("quest_ngoai_o_tokkri")
        if tpl is None:
            return False, 0.0
        screen = self.capture_screen((45, 155, 290, 235))
        if screen is None or screen.size == 0:
            return False, 0.0
        scr_m = (cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY) > 155).astype(np.uint8) * 255
        tpl_g = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY) if tpl.ndim == 3 else tpl
        tpl_m = (tpl_g > 155).astype(np.uint8) * 255
        sh, sw = scr_m.shape[:2]
        th, tw = tpl_m.shape[:2]
        if tw >= sw or th >= sh:
            return False, 0.0
        res = cv2.matchTemplate(scr_m, tpl_m, cv2.TM_CCOEFF_NORMED)
        _, mx, _, _ = cv2.minMaxLoc(res)
        return float(mx) >= threshold, float(mx)

    def is_tang_cap_open(self, threshold=0.68):
        """Nhận diện bảng [TĂNG CẤP] bằng White-Mask."""
        return self._match_white_mask_template("tang_cap_banner", (70, 300, 440, 440), threshold=threshold)

    def is_timer_four_dashes_open(self, threshold=0.72):
        """Nhận diện đồng hồ ải chuyển thành [--:--] bằng Grayscale đa tỉ lệ (Boss đã chết)."""
        return self._match_gray_multiscale("timer_four_dashes", (540, 20, 800, 120), threshold=threshold)

    def is_co_ban_chien_dau_open(self, threshold=0.68):
        """Nhận diện bảng hướng dẫn [Cơ Bản Chiến Đấu] có [P] Bỏ qua."""
        return self._match_white_mask_template("co_ban_chien_dau", (120, 20, 430, 95), threshold=threshold)

    def _walk_to_crystal_pillar(self, max_seconds=10.0):
        """Chờ dứt chiêu 0.4s -> Tap V 2 nhịp cho cam xoay hẳn về Cột Thủy Tinh -> Đi thẳng W tới khi hiện 3 lựa chọn."""
        time.sleep(0.4)
        self.log("-> Tap [V] 2 nhịp & đợi xoay cam về Cột Thủy Tinh...")
        self.press_key("v", hold=0.12, delay=0.7)
        self.press_key("v", hold=0.12, delay=1.2)
        self.log(f"-> Đi thẳng [W] (tối đa {max_seconds:.0f}s) tới khi hiện 3 lựa chọn Cột Thủy Tinh...")
        pydirectinput.keyDown("w")
        t_walk = time.time()
        try:
            while time.time() - t_walk < max_seconds:
                self.check_hotkeys()
                if self.is_tang_cap_open(threshold=0.68)[0]:
                    self.click(683, 500, delay=0.3, move_wait=0.15, label="Đóng bảng Tăng Cấp")
                ok_crys, sc_crys = self.is_crystal_pillar_open(threshold=0.68)
                if ok_crys:
                    self.log(f"-> [OK] Đã hiện 3 lựa chọn Cột Thủy Tinh (score={sc_crys:.2f}) sau {time.time() - t_walk:.1f}s!")
                    return True
                time.sleep(0.18)
        finally:
            self.release_movement_keys()
            time.sleep(0.15)
        return False

    def _fight_boss_until_four_dashes(self, include_q=True, timeout=90.0):
        """Spam combo đánh Boss đến khi đồng hồ thành [--:--] hoặc thấy Cột Thủy Tinh."""
        keys = ("1", "2", "3", "q", "e") if include_q else ("1", "2", "3", "e")
        self.log(f"-> Spam combo {list(keys)} đến khi đồng hồ thành [--:--]...")
        t0 = time.time()
        while time.time() - t0 < timeout:
            self.check_hotkeys()
            for k in keys:
                self.check_hotkeys()
                self.press_key(k, hold=0.06, delay=0.14)
            if self.is_tang_cap_open(threshold=0.68)[0]:
                self.click(683, 500, delay=0.3, move_wait=0.15, label="Đóng bảng Tăng Cấp")
            ok_dash, sc_dash = self.is_timer_four_dashes_open(threshold=0.72)
            if ok_dash:
                self.log(f"-> [Mắt Thần] Đồng hồ đã chuyển [--:--] (score={sc_dash:.2f}) -> Boss đã xong!")
                return True
            if self.is_crystal_pillar_open(threshold=0.72)[0]:
                self.log("-> [OK] Đã thấy sẵn Cột Thủy Tinh!")
                return True
        return False

    def run_test_50_clone_once(self, stage2_turns=5):
        """Test 50 Clone: Ải 1 (Ngoại Ô) -> Tiếp tục khiêu chiến -> Ải 2 (Boss + Q/E -> --:--) -> Khiêu chiến lại `stage2_turns` lần -> Thoát."""
        self.log("\n=== [TEST 50 CLONE: NGOẠI Ô -> BOSS -> KHIÊU CHIẾN LẠI] ===")
        self.force_foreground()
        time.sleep(0.3)

        # --- ẢI 1: NGOẠI Ô ---
        self.log("-> [Ải 1 - Bước 1] Đi thẳng [W] 4.0s + nhấp nhẹ [Shift]...")
        pydirectinput.keyDown("w")
        time.sleep(0.12)
        pydirectinput.keyDown("shift")
        time.sleep(0.12)
        pydirectinput.keyUp("shift")
        try:
            self._sleep_hotkeys(3.8)
        finally:
            self.release_movement_keys()
            time.sleep(0.12)

        quest_bbox = (45, 155, 295, 240)
        q0_img = self.capture_screen(quest_bbox)
        q0_mask = (cv2.cvtColor(q0_img, cv2.COLOR_BGR2GRAY) > 155).astype(np.uint8) * 255 if (q0_img is not None and q0_img.size > 0) else None

        self.log("-> [Ải 1 - Bước 2] Spam [1, 2, 3, V] liên tục đến khi thanh nhiệm vụ thay đổi...")
        t_fight = time.time()
        changed_hits = 0
        crystal_found = False
        while time.time() - t_fight < 90.0:
            self.check_hotkeys()
            for k in ("1", "2", "3", "v"):
                self.check_hotkeys()
                self.press_key(k, hold=0.06, delay=0.14)
            if self.is_tang_cap_open(threshold=0.68)[0]:
                self.click(683, 500, delay=0.35, move_wait=0.15, label="Đóng bảng Tăng Cấp")
            if self.is_crystal_pillar_open(threshold=0.74)[0]:
                crystal_found = True
                break
            if q0_mask is not None and (time.time() - t_fight) >= 3.0:
                q_now = self.capture_screen(quest_bbox)
                if q_now is not None and q_now.size > 0:
                    qn_mask = (cv2.cvtColor(q_now, cv2.COLOR_BGR2GRAY) > 155).astype(np.uint8) * 255
                    sim = float(cv2.matchTemplate(qn_mask, q0_mask, cv2.TM_CCOEFF_NORMED)[0, 0])
                    if sim < 0.62:
                        changed_hits += 1
                        if changed_hits >= 2:
                            self.log(f"-> [Mắt Thần Quest] Thanh nhiệm vụ đã thay đổi (sim={sim:.2f})!")
                            break
                    else:
                        changed_hits = 0

        if not crystal_found:
            crystal_found = self._walk_to_crystal_pillar(max_seconds=10.0)
        if not crystal_found:
            self.log("-> [Fallback Ellie] Chưa bắt được mẫu Cột Thủy Tinh (bị hình Ellie che?) -> Bấm [Tiếp tục khiêu chiến] (1006, 360) + [F] x2...")
            self.click(1006, 360, delay=0.6, move_wait=0.20, label="Tiếp tục khiêu chiến (Ellie)")

        # --- CHUYỂN TIẾP SANG ẢI 2 ---
        self.log("-> [Chuyển Ải 2] Tap 2 lần vào [Tiếp tục khiêu chiến] (F) & xác nhận...")
        self.press_key("f", hold=0.10, delay=0.75)
        self.press_key("f", hold=0.10, delay=0.80)
        if self.is_crystal_pillar_open(threshold=0.68)[0]:
            self.click(1015, 395, delay=0.6, move_wait=0.15, label="Click Tiếp tục khiêu chiến")
        # Xác nhận nếu có bảng xác nhận
        self.click(849, 533, delay=0.8, move_wait=0.15, label="Xác nhận tiếp tục (nếu có)")
        self.wait_for_dungeon_entered(stage_label="Ải 2 (Boss Tokkri)", min_wait=1.5, timeout=25.0, post_buffer=0.6)

        # --- ẢI 2 LẦN 1 (CÓ CUTSCENE + CƠ BẢN CHIẾN ĐẤU + Q/E) ---
        self.log("-> [Ải 2 - Lần 1] Đi thẳng [W] vào Cutscene Boss...")
        pydirectinput.keyDown("w")
        t_boss_walk = time.time()
        try:
            while time.time() - t_boss_walk < 14.0:
                self.check_hotkeys()
                if self.is_co_ban_chien_dau_open(threshold=0.68)[0] or self.is_cutscene_skip_open(threshold=0.65)[0]:
                    break
                if not self.is_dungeon_hud_open(threshold=0.58)[0] and (time.time() - t_boss_walk) >= 2.0:
                    self.log("-> [Mắt Thần] Đã vào Cutscene Boss!")
                    break
                time.sleep(0.20)
        finally:
            self.release_movement_keys()

        self.log("-> Chờ bảng [Cơ Bản Chiến Đấu] / [P Bỏ qua] (tối đa 25s)...")
        t_tut = time.time()
        while time.time() - t_tut < 25.0:
            self.check_hotkeys()
            if self.is_co_ban_chien_dau_open(threshold=0.68)[0] or self.is_cutscene_skip_open(threshold=0.65)[0]:
                self.log("-> [P Bỏ qua] Bấm [P] -> Xác nhận bỏ qua (849, 533)!")
                self.press_key("p", hold=0.10, delay=0.75)
                self.click(849, 533, delay=0.8, move_wait=0.15, label="Xác nhận bỏ qua")
                break
            self._sleep_hotkeys(0.25)

        self.press_key("tab", hold=0.08, delay=0.35)
        self._fight_boss_until_four_dashes(include_q=True, timeout=90.0)
        if not self.is_crystal_pillar_open(threshold=0.68)[0]:
            self._walk_to_crystal_pillar(max_seconds=10.0)

        # --- KHIÊU CHIẾN LẠI (LẦN 2+) ĐẾN KHI ĐỦ `stage2_turns` HOẶC HẾT LƯỢT -> THOÁT ẢI ---
        for repeat_idx in range(2, max(2, int(stage2_turns) + 1)):
            if not self.is_crystal_pillar_open(threshold=0.65)[0]:
                break
            self.log(f"-> [Ải 2 - Lần {repeat_idx}] Bấm [E] (Khiêu chiến lại) -> Xác nhận (849, 533)...")
            self.press_key("e", hold=0.12, delay=0.75)
            self.click(849, 533, delay=1.2, move_wait=0.15, label="Xác nhận khiêu chiến lại")
            # Nếu vẫn còn kẹt cột thủy tinh (hết lượt / hết pin) -> Thoát Phó Bản [C]
            if self.is_crystal_pillar_open(threshold=0.65)[0]:
                self.log("-> Hết lượt khiêu chiến lại -> Bấm [C] Thoát Phó Bản!")
                self.press_key("c", hold=0.12, delay=1.0)
                return True
            self.wait_for_dungeon_entered(stage_label=f"Ải 2 Lần {repeat_idx}", min_wait=1.5, timeout=20.0, post_buffer=0.5)
            self.log(f"-> [Ải 2 - Lần {repeat_idx}] Đi thẳng [W] 5.0s tới khu vực Boss...")
            pydirectinput.keyDown("w")
            try:
                self._sleep_hotkeys(5.0)
            finally:
                self.release_movement_keys()
                time.sleep(0.15)
            self.press_key("tab", hold=0.08, delay=0.35)
            self._fight_boss_until_four_dashes(include_q=False, timeout=90.0)
            if not self.is_crystal_pillar_open(threshold=0.65)[0]:
                self._walk_to_crystal_pillar(max_seconds=10.0)

        if self.is_crystal_pillar_open(threshold=0.68)[0]:
            self.log("-> Hoàn tất lượt test -> Bấm [C] Thoát Phó Bản!")
            self.press_key("c", hold=0.12, delay=1.0)
        return True

    # --------------------------------------------------------------------------
    # SỰ KIỆN 50 CLONE: CHỌN CICI -> TẠO NV -> ĐẶT TÊN -> NGOẠI Ô -> NHẬP MÃ MỜI
    # --------------------------------------------------------------------------
    def _clone_paste_text(self, text_val):
        """Copy `text_val` vào clipboard Windows rồi dán bằng Ctrl+V (fallback gõ từng ký tự)."""
        try:
            r = tk.Tk()
            r.withdraw()
            r.clipboard_clear()
            r.clipboard_append(str(text_val))
            r.update()
            r.destroy()
            time.sleep(0.15)
            pydirectinput.keyDown("ctrl")
            time.sleep(0.05)
            pydirectinput.press("v")
            time.sleep(0.05)
            pydirectinput.keyUp("ctrl")
            return True
        except Exception:
            for ch in str(text_val):
                self.press_key(ch, hold=0.04, delay=0.05)
            return False

    def _clone_skip_cutscene_if_any(self, max_wait=6.0):
        """Quét [P Bỏ qua] trong tối đa `max_wait` giây; nếu thấy thì bấm P + xác nhận (849, 533)."""
        t0 = time.time()
        skipped = False
        while time.time() - t0 < max_wait:
            self.check_hotkeys()
            if self.is_cutscene_skip_open(threshold=0.62)[0]:
                self.log("-> [50 Clone] Thấy [P Bỏ qua] -> Bấm [P] + Xác nhận (849, 533)!")
                self.press_key("p", hold=0.08, delay=0.35)
                self.click(849, 533, delay=0.7, move_wait=0.15, label="Xác nhận bỏ qua")
                skipped = True
                time.sleep(0.35)
            else:
                if skipped:
                    break
                time.sleep(0.30)
        return skipped

    def _clone_dismiss_tang_cap_if_any(self):
        if self.is_tang_cap_open(threshold=0.65)[0]:
            self.log("-> [50 Clone] Phát hiện bảng [TĂNG CẤP] -> Bấm bỏ qua (683, 500)...")
            self.click(683, 500, delay=0.8, move_wait=0.15, label="Đóng bảng Tăng Cấp")
            return True
        return False

    def _clone_walk_wv_until_p(self, max_seconds=15.0, label="Đi tới hội thoại"):
        """Giữ W + tap V liên tục cho tới khi xuất hiện [P Bỏ qua], bấm P + xác nhận."""
        self.log(f"-> [50 Clone - {label}] Giữ [W] + bấm [V] liên tục (tối đa {max_seconds:.0f}s)...")
        pydirectinput.keyDown("w")
        t0 = time.time()
        found_p = False
        try:
            while time.time() - t0 < max_seconds:
                self.check_hotkeys()
                self._clone_dismiss_tang_cap_if_any()
                if self.is_cutscene_skip_open(threshold=0.62)[0]:
                    found_p = True
                    break
                self.press_key("v", hold=0.08, delay=0.35)
        finally:
            self.release_movement_keys()
            time.sleep(0.15)
        if found_p:
            self.press_key("p", hold=0.08, delay=0.35)
            self.click(849, 533, delay=0.8, move_wait=0.15, label=f"Xác nhận bỏ qua ({label})")
        return found_p

    def run_50_clone_from_naming(self, char_name, invite_code, stage2_turns=5):
        """
        Chạy từ bước Đặt Tên -> Bico -> Lên cấp 2 -> Mặc Áo Khởi Đầu -> Lumi -> Ngoại Ô ->
        cày ải 2 (`stage2_turns` lần) -> Hoạt Động (Bạn Bè Đồng Hành) nhập `invite_code` ->
        ESC ra Sảnh -> Đổi tài khoản (solaplay acc 1).
        """
        self.log(f"\n=== [50 CLONE: ĐẶT TÊN '{char_name}' -> LV10 -> MÃ MỜI '{invite_code}'] ===")
        self.force_foreground()

        # 1. Đặt tên nhân vật
        self.log(f"-> [Bước Đặt Tên] Nhập tên '{char_name}' & bấm XÁC ĐỊNH...")
        self.click_coord("dat_ten_input", delay=0.5, move_wait=0.20)
        self._clone_paste_text(char_name)
        self._sleep_hotkeys(0.4)
        self.click_coord("dat_ten_xac_dinh", delay=1.8, move_wait=0.20)

        # 2. Nói chuyện tiếp với Bico -> bấm P bỏ qua -> Lên cấp 2
        self._clone_skip_cutscene_if_any(max_wait=7.0)
        self._sleep_hotkeys(1.5)
        self._clone_dismiss_tang_cap_if_any()
        self.click(683, 500, delay=0.8, move_wait=0.15, label="Bỏ qua tăng cấp 2 (nếu có)")

        # 3. Ellie hướng dẫn mặc trang bị: ESC -> Trang Bị -> Áo khởi đầu -> Mặc -> ESC
        self.log("-> [Mặc Trang Bị] Bấm ESC -> Trang Bị -> Áo Khởi Đầu -> Mặc -> ESC...")
        self.press_esc(delay=1.2)
        self.click_coord("esc_trang_bi", delay=1.4, move_wait=0.22)
        self.click_coord("ao_khoi_dau", delay=1.0, move_wait=0.22)
        self.click_coord("trang_bi_mac", delay=1.0, move_wait=0.22)
        self.press_esc(delay=1.0)
        self._clone_dismiss_tang_cap_if_any()

        # 4. Bấm V + W spam V tới khi gặp Lumi -> P bỏ qua -> Chuyển tới Thám Hiểm
        self._clone_walk_wv_until_p(max_seconds=16.0, label="Hội thoại Lumi")
        self._sleep_hotkeys(2.0)

        # 5. Chọn Ngoại Ô -> Khiêu Chiến Đơn -> Vào ải
        self.log("-> [Thám Hiểm] Chọn Ngoại Ô -> Khiêu Chiến Đơn...")
        self.click_coord("tham_hiem_ngoai_o", delay=1.2, move_wait=0.22)
        self.click_coord("khieu_chien_don", delay=1.2, move_wait=0.22)
        self.wait_for_dungeon_entered(stage_label="Ngoại Ô (Clone)", min_wait=2.0, timeout=35.0, post_buffer=0.6)
        self._clone_skip_cutscene_if_any(max_wait=5.0)

        # 6. Chạy trong ải Ngoại Ô -> Boss & lặp ải 2 (`stage2_turns` lần)
        self.run_test_50_clone_once(stage2_turns=stage2_turns)
        self.wait_for_lobby_loaded(min_wait=2.5, timeout=25.0, stable_hits=2, post_buffer=1.0)
        self._clone_dismiss_tang_cap_if_any()

        # 7. Nhập mã mời sự kiện Bạn Bè Đồng Hành
        code_clean = str(invite_code or "").strip()
        if code_clean:
            self.log(f"-> [Sự Kiện] Mở Hoạt Động -> Bạn Bè Đồng Hành -> Nhập mã '{code_clean}'...")
            self.click_coord("icon_hoat_dong", delay=1.5, move_wait=0.22)
            self.click_coord("tab_ban_be_dong_hanh", delay=1.2, move_wait=0.22)
            self.click_coord("btn_khoa_ma_moi", delay=1.0, move_wait=0.22)
            self.click_coord("input_ma_moi", delay=0.5, move_wait=0.20)
            self._clone_paste_text(code_clean)
            self._sleep_hotkeys(0.4)
            self.click_coord("btn_chap_nhan_ma", delay=1.0, move_wait=0.22)
            self.click_coord("btn_xac_nhan_ma", delay=1.5, move_wait=0.22)
            self.press_esc(delay=1.0)
            self.press_esc(delay=1.0)
        else:
            self.log("-> [Bỏ qua Mã Mời] Chưa nhập mã mời trong tab 50 Clone.")

        # 8. Đổi tài khoản để sang Cici tiếp theo (ESC -> Cài đặt -> Đổi/Thoát tài khoản -> solaplay acc 1)
        self.log("-> [Đổi Server/Tài khoản] Thoát ra màn hình ngoài chọn lại tài khoản đầu tiên...")
        self.open_char_select_from_dungeon(use_char_select_detect=False)
        self.press_esc(delay=1.5)
        self.click(683, 500, delay=1.5, move_wait=0.20, label="Bấm màn hình hiện solaplay")
        self.click_coord("solaplay_acc_1", delay=2.0, move_wait=0.22)
        return True

    def run_50_clone_single_cici(self, cici_num, char_name, invite_code, stage2_turns=5):
        """Chạy trọn vẹn 1 Cici (1..6): Chọn Cici -> Skip intro -> Thoát hướng dẫn -> Thầy Rối Quỷ -> Đặt tên -> LV10 -> Mã mời."""
        cici_key = f"cici_{int(cici_num)}"
        self.log(f"\n=== [50 CLONE: BẮT ĐẦU CICI {cici_num} | TÊN '{char_name}'] ===")
        self.force_foreground()

        # 1. Chọn dòng server ở màn hình ngoài -> Tab Việt Nam -> Cici 1..6 -> bấm vào màn hình
        self.click_coord("cici_main_bar", delay=1.2, move_wait=0.22)
        self.click_coord("cici_tab_vietnam", delay=1.0, move_wait=0.22)
        if cici_key in COORDS:
            self.click_coord(cici_key, delay=1.5, move_wait=0.22)
        self.click(683, 500, delay=2.0, move_wait=0.20, label="Vào màn hình giới thiệu")

        # 2. Chờ load & bấm P bỏ qua intro -> Giao diện chiến đấu -> Thoát ải bằng Icon Cửa trên
        self._clone_skip_cutscene_if_any(max_wait=20.0)
        if self.wait_for_dungeon_entered(stage_label="Hướng dẫn đầu game", min_wait=1.5, timeout=25.0, post_buffer=0.5):
            self.log("-> [50 Clone] Thoát ải hướng dẫn chiến đấu bằng Icon Cửa (765, 72)...")
            self._safe_exit_via_door_icon()

        # 3. Màn hình Tạo Nhân Vật: Chọn Thầy Rối Quỷ (liềm đỏ) -> Bắt đầu
        self._sleep_hotkeys(3.0)
        self.log("-> [Tạo Nhân Vật] Chọn Thầy Rối Quỷ (77, 434) -> Bắt đầu (1110, 622)...")
        self.click_coord("thay_roi_quy", delay=2.0, move_wait=0.22)
        self.click_coord("tao_nv_bat_dau", delay=2.5, move_wait=0.22)

        # 4. Đợi load tân thủ (có P thì bấm P bỏ qua, không có thì đợi tới Ellie)
        self._clone_skip_cutscene_if_any(max_wait=18.0)

        # 5. Dùng W + V tới Ellie -> P bỏ qua -> Đợi 1.8s Chương 1 -> W + V 5s + Space x2 + Shift x1 -> Pico (P)
        self._clone_walk_wv_until_p(max_seconds=15.0, label="Hội thoại Ellie")
        self._sleep_hotkeys(1.8)

        self.log("-> [50 Clone] W + V 5.0s -> Space x2 + Shift x1 -> tới Pico...")
        pydirectinput.keyDown("w")
        t_ch1 = time.time()
        try:
            while time.time() - t_ch1 < 5.0:
                self.check_hotkeys()
                self.press_key("v", hold=0.08, delay=0.35)
        finally:
            self.release_movement_keys()
        self.press_key("space", hold=0.08, delay=0.25)
        self.press_key("space", hold=0.08, delay=0.25)
        self.press_key("shift", hold=0.10, delay=0.35)

        self._clone_walk_wv_until_p(max_seconds=14.0, label="Hội thoại Pico")
        self._sleep_hotkeys(1.0)

        # 6. Đặt tên -> LV10 -> Mã mời -> Đổi tài khoản
        return self.run_50_clone_from_naming(char_name=char_name, invite_code=invite_code, stage2_turns=stage2_turns)

    def run_50_clone_session(self, invite_code="", stage2_turns=5, base_name="tzu", start_idx=1, cici_start=1, cici_end=6, on_clone_done=None):
        """Chạy liên hoàn từ Cici `cici_start` đến `cici_end` với tên tự tăng `base_name + idx`."""
        cici_start = max(1, min(6, int(cici_start)))
        cici_end = max(cici_start, min(6, int(cici_end)))
        cur_idx = max(1, int(start_idx))
        base_clean = (base_name or "tzu").strip() or "tzu"
        self.log(f"\n=== [BẮT ĐẦU 50 CLONE: CICI {cici_start}->{cici_end} | TÊN {base_clean}{cur_idx}+ | ẢI 2 x{stage2_turns}] ===")
        for cici_num in range(cici_start, cici_end + 1):
            self.check_hotkeys()
            char_name = f"{base_clean}{cur_idx}"
            ok = self.run_50_clone_single_cici(
                cici_num=cici_num,
                char_name=char_name,
                invite_code=invite_code,
                stage2_turns=stage2_turns,
            )
            if not ok:
                self.log(f"[!] Dừng 50 Clone tại Cici {cici_num} ({char_name}).")
                return False
            cur_idx += 1
            if on_clone_done:
                try:
                    on_clone_done(cur_idx)
                except Exception:
                    pass
        self.log(f"[OK] Đã hoàn tất chuỗi Cici {cici_start}->{cici_end}!")
        return True

    # --------------------------------------------------------------------------
    # TÍNH NĂNG VẬT PHẨM: MUA 2 HỘP TINH THỂ, DÙNG VÉ SẠP, VÉ MẬT, CHÌA RAID
    # --------------------------------------------------------------------------
    def open_bag_consumables(self):
        self.log("-> Mở Túi Đồ bằng phím B...")
        self.force_foreground()
        self.press_key('b', hold=0.20, delay=2.2)
        self.log("-> Chọn ô thứ 4: Tab Bình Thuốc (Tiêu Hao) tại (1285, 79)...")
        self.click_coord("tab_tieu_hao_bag", delay=1.8, move_wait=0.35, clicks=1)

    def close_bag(self):
        self.log("-> Đóng Túi Đồ về Sảnh (bấm phím B)...")
        self.press_key('b', hold=0.15, delay=1.5)

    def run_mua_hop_tinh_the(self, box_type="Hộp 1", plus_clicks=12):
        """
        Vào Cửa Hàng (1155, 86) -> Đổi Điểm (96, 562).
        box_type: 'Hộp 1', 'Hộp 2', 'Cả 2', hoặc 'Tắt'.
        Mặc định bấm [+] 12 lần.
        """
        if str(box_type).strip() in ["Tắt", "Không", "None", "0"]:
            self.log("-> Mua Hộp Tinh Thể: Đã chọn Tắt (Bỏ qua).")
            return

        self.log(f"\n=== VÀO CỬA HÀNG MUA HỘP TINH THỂ KỲ DỊ ({box_type}) ===")
        self.force_foreground()
        time.sleep(0.4)
        self.log("-> Bước 1: Mở Cửa Hàng (1155, 86)...")
        self.click_coord("btn_cua_hang", delay=2.2, move_wait=0.30)
        self.log("-> Bước 2: Bấm mục [Đổi Điểm] (96, 562)...")
        self.click_coord("btn_doi_diem", delay=1.8, move_wait=0.28)

        do_box1 = box_type in ["Hộp 1", "Cả 2", "1", "both"]
        do_box2 = box_type in ["Hộp 2", "Cả 2", "2", "both"]

        # Mua Hộp 1
        if do_box1:
            self.log("-> Chọn Hộp Tinh Thể 1 (477, 224)...")
            self.click_coord("hop_the_ky_di_1", delay=1.4, move_wait=0.25)
            self.log(f"   + Bấm [+] tăng số lượng ({plus_clicks} lần)...")
            self.spam_click(COORDS["btn_tang_hop_the"][0], COORDS["btn_tang_hop_the"][1], count=plus_clicks, interval=0.08)
            time.sleep(0.4)
            self.log("   + Bấm [Mua] (1118, 736)...")
            self.click_coord("btn_bam_mua_hop_the", delay=1.5, move_wait=0.22)
            self.log("   + Bấm [Xác Nhận] Mua Hộp 1 (891, 524)...")
            self.click_coord("btn_xac_nhan_mua_hop", delay=1.8, move_wait=0.25)
            self.log("   + Bấm ESC đóng bảng mua Hộp 1...")
            self.press_esc(delay=1.5)
            time.sleep(0.4)

        # Mua Hộp 2
        if do_box2:
            self.log("-> Chọn Hộp Tinh Thể 2 (751, 241)...")
            self.click_coord("hop_the_ki_di_2", delay=1.4, move_wait=0.25)
            self.log(f"   + Bấm [+] tăng số lượng ({plus_clicks} lần)...")
            self.spam_click(COORDS["btn_tang_hop_the"][0], COORDS["btn_tang_hop_the"][1], count=plus_clicks, interval=0.08)
            time.sleep(0.4)
            self.log("   + Bấm [Mua] (1118, 736)...")
            self.click_coord("btn_bam_mua_hop_the", delay=1.5, move_wait=0.22)
            self.log("   + Bấm [Xác Nhận] Mua Hộp 2 (891, 524)...")
            self.click_coord("btn_xac_nhan_mua_hop", delay=1.8, move_wait=0.25)
            self.log("   + Bấm ESC đóng bảng mua Hộp 2...")
            self.press_esc(delay=1.2)
            time.sleep(0.4)

        # Thoát Cửa Hàng về sảnh
        self.log(f"-> Mua xong {box_type}, bấm ESC thoát Cửa Hàng về Sảnh...")
        time.sleep(0.5)
        self.press_esc(delay=1.6)
        self.log(f"[OK] Đã hoàn thành Mua Hộp Tinh Thể ({box_type})!")

    def run_mua_2_hop_tinh_the(self, plus_clicks=12):
        self.run_mua_hop_tinh_the(box_type="Cả 2", plus_clicks=plus_clicks)

    def _click_dung_button(self, item_x, delay=1.5, label="Bấm DÙNG"):
        """
        Tìm và bấm chính xác nút xanh [DÙNG] trong tooltip vật phẩm mở ra bên trái ô item_x.
        Ưu tiên template 'btn_dung', dự phòng nhận diện vùng màu xanh dương của nút [DÙNG].
        """
        x1 = max(250, int(item_x) - 420)
        x2 = min(1360, int(item_x) + 15)
        search_bbox = (x1, 80, x2, 765)

        found_dung, dx, dy, score = self.find_template("btn_dung", bbox=search_bbox, threshold=0.65)
        if found_dung:
            self.log(f"-> Tìm thấy nút [DÙNG] tại ({dx}, {dy}) (score={score:.2f})")
            self.click(dx, dy, delay=delay, label=label)
            return True

        sub = self.capture_screen(bbox=search_bbox)
        if sub is not None:
            b, g, r = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
            blue_mask = (b > 195) & (r < 105) & (g > 95)
            if np.count_nonzero(blue_mask) >= 450:
                ys, xs = np.where(blue_mask)
                dx = x1 + int(np.median(xs))
                dy = 80 + int(np.median(ys))
                self.log(f"-> Nhận diện màu nút [DÙNG] tại ({dx}, {dy})")
                self.click(dx, dy, delay=delay, label=label)
                return True

        self.log(f"[!] Không tìm thấy nút [DÙNG] cạnh item x={item_x} (score={score:.2f}).")
        return False

    def _find_dat_ve_button(self):
        """Tìm nút vàng [NHẤN GIỮ ĐỂ ĐẶT] trong bảng Mất Vé Mật."""
        found_dv, vx, vy, score = self.find_template("btn_dat_ve", bbox=(500, 400, 1100, 700), threshold=0.60)
        if found_dv:
            return vx, vy

        bbox = (620, 440, 1060, 680)
        sub = self.capture_screen(bbox=bbox)
        if sub is not None:
            b, g, r = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
            gold_mask = (r > 195) & (g > 130) & (g < 225) & (b < 85)
            if np.count_nonzero(gold_mask) >= 800:
                ys, xs = np.where(gold_mask)
                return bbox[0] + int(np.median(xs)), bbox[1] + int(np.median(ys))

        return 830, 545

    def run_mo_hop_doi_chia(self, keys_map=None):
        """
        Quy trình mở Hộp Tinh Thể trong Túi Đồ để đổi 8 loại Chìa Khóa Raid:
        1. Bấm B mở Túi Đồ -> chọn Tab Tiêu Hao (1303, 72)
        2. Nhận diện ô Hộp Tinh Thể bằng template matching (hoặc tọa độ mặc định)
        3. Bấm nút [DÙNG] / [MỞ NHIỀU] (1109, 571)
        4. Trong bảng Chọn Thưởng: Bấm [+] cho từng loại chìa khóa theo cấu hình
        5. Bấm [Đổi Chìa] (813, 631) -> Bấm [Xác Nhận Đổi Chìa] (854, 528)
        6. Bấm ESC đóng bảng thưởng -> Bấm B đóng Túi Đồ về Sảnh.
        """
        self.log("\n=== MỞ HỘP TINH THỂ ĐỔI 8 CHÌA KHÓA RAID ===")
        self.open_bag_consumables()
        time.sleep(0.5)

        # 1. Tìm ô Hộp Tinh Thể trong túi đồ
        self.log("-> Quét tìm [Hộp Tinh Thể] trong Tab Tiêu Hao...")
        found, bx, by, score = self.find_template("hop_tinh_the", bbox=(960, 100, 1360, 710), threshold=0.62)
        if not found:
            self.log("-> Chưa thấy ở trang 1, cuộn nhẹ chuột tìm tiếp...")
            self.force_foreground()
            win32api.SetCursorPos((1150, 400))
            for _ in range(5):
                win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, -120, 0)
                time.sleep(0.04)
            time.sleep(0.6)
            found, bx, by, score = self.find_template("hop_tinh_the", bbox=(960, 100, 1360, 710), threshold=0.62)

        if found:
            self.log(f"-> Tìm thấy Hộp Tinh Thể tại ({bx}, {by}) (score={score:.2f})")
            self.click(bx, by, delay=1.0, move_wait=0.25, label="Chọn Hộp Tinh Thể")
        else:
            self.log(f"-> Không khớp ảnh (score={score:.2f}), click vào ô mặc định (1239, 213)...")
            bx, by = 1239, 213
            self.click(bx, by, delay=1.0, move_wait=0.25, label="Chọn Hộp Tinh Thể mặc định")

        # 2. Bấm nút [MỞ NHIỀU] trên tooltip Hộp Tinh Thể Kỳ Dị để vào giao diện lấy chìa khóa
        time.sleep(0.6)
        self.log("-> Đang tìm và bấm nút [MỞ NHIỀU] trên bảng Hộp Tinh Thể...")
        found_mn, mx, my, score_mn = self.find_template("btn_mo_nhieu", bbox=(800, 450, 1366, 768), threshold=0.65)
        if found_mn:
            self.log(f"-> Nhận diện chính xác nút [MỞ NHIỀU] tại ({mx}, {my}) (score={score_mn:.2f})")
            self.click(mx, my, delay=2.0, move_wait=0.25, label="Bấm Mở Nhiều")
        else:
            self.log("-> Bấm nút [MỞ NHIỀU] theo tọa độ chuẩn (1128, 661)...")
            self.click(1128, 661, delay=2.0, move_wait=0.25, label="Bấm Mở Nhiều (1128, 661)", clicks=2)

        time.sleep(0.8)
        self.log("-> Bảng [CHỌN THƯỞNG] đã mở: Tiến hành đổi 8 loại chìa khóa...")

        keys_row1 = [
            ("l8", "Chìa L8", (425, 422)),
            ("t8", "Chìa T8", (584, 425)),
            ("s8", "Chìa S8", (733, 424)),
            ("h4", "Chìa H4", (889, 425)),
            ("k8", "Chìa K8", (1043, 425)),
        ]
        keys_row2 = [
            ("d8", "Chìa D8", (428, 496)),
            ("q8", "Chìa Q8", (580, 495)),
            ("v8", "Chìa V8", (736, 496)),
        ]

        # 2a. Bấm tăng số lượng các chìa Hàng 1
        self.log("-> Đổi chìa Hàng 1 (L8, T8, S8, H4, K8)...")
        for k_id, k_name, coord in keys_row1:
            self.check_hotkeys()
            cnt = 3
            if keys_map and k_id in keys_map:
                try:
                    cnt = int(keys_map[k_id])
                except Exception:
                    cnt = 3
            if cnt > 0:
                self.log(f"   + Bấm {cnt} lần nút [+] [{k_name}] ({coord[0]}, {coord[1]})...")
                self.spam_click(coord[0], coord[1], count=cnt, interval=0.10, label=f"Tăng {k_name}")
                time.sleep(0.2)

        # 2b. Nắm giữ chuột ở giữa danh sách kéo lên để hiển thị Hàng 2 (D8, Q8, V8)
        self.log("-> Nắm giữ chuột ở giữa danh sách kéo lên để hiển thị hàng chìa D8, Q8, V8...")
        self.mouse_drag(start_x=683, start_y=540, end_x=683, end_y=360, steps=15, step_delay=0.02, post_wait=0.4, label="Kéo cuộn bảng chìa khóa")
        # Cuộn nhẹ thêm con lăn để đảm bảo danh sách đã chạm đáy
        self.force_foreground()
        win32api.SetCursorPos((683, 450))
        for _ in range(3):
            win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, -120, 0)
            time.sleep(0.04)
        time.sleep(0.4)

        # 2c. Bấm tăng số lượng các chìa Hàng 2
        self.log("-> Đổi chìa Hàng 2 (D8, Q8, V8)...")
        for k_id, k_name, coord in keys_row2:
            self.check_hotkeys()
            cnt = 3
            if keys_map and k_id in keys_map:
                try:
                    cnt = int(keys_map[k_id])
                except Exception:
                    cnt = 3
            if cnt > 0:
                self.log(f"   + Bấm {cnt} lần nút [+] [{k_name}] ({coord[0]}, {coord[1]})...")
                self.spam_click(coord[0], coord[1], count=cnt, interval=0.10, label=f"Tăng {k_name}")
                time.sleep(0.2)

        # 3. Bấm [ĐỔI CHÌA] (813, 631)
        self.log("-> Bấm nút [Đổi Chìa] (813, 631)...")
        self.click_coord("btn_doi_chia", delay=1.5, move_wait=0.25)

        # 4. Bấm [XÁC NHẬN ĐỔI CHÌA] (854, 528)
        self.log("-> Bấm nút [Xác Nhận Đổi Chìa] (854, 528)...")
        self.click_coord("btn_xac_nhan_doi_chia", delay=1.8, move_wait=0.25)

        # 5. Thoát giao diện về Sảnh
        self.log("-> Bấm ESC đóng bảng thông báo nhận chìa...")
        self.press_esc(delay=1.2)
        time.sleep(0.4)
        self.close_bag()
        self.log("[OK] Đã hoàn thành Mở Hộp Đổi 8 Chìa Khóa Raid!")
        return True

    def run_use_keys(self, keys_map=None):
        """
        Quy trình Dùng / Mở 8 loại Chìa Khóa Raid trong Túi Đồ:
        1. Bấm B mở Túi Đồ -> Chọn Tab Tiêu Hao (1303, 72).
        2. Duyệt qua 8 loại chìa: L8, T8, S8, H4, K8, D8, Q8, V8.
        3. Với mỗi chìa:
           - Quét tìm ảnh template chìa trong vùng Túi Đồ bbox=(960, 100, 1360, 710).
           - Nếu trang 1 chưa có, cuộn nhẹ chuột tìm tiếp.
           - Nếu tìm thấy: Click vào ô chìa khóa.
           - Bấm nút [DÙNG] trong bảng thông tin bên trái (mặc định 3 lần/chìa).
        4. Bấm ESC / B đóng Túi Đồ về Sảnh an toàn.
        """
        self.log("\n=== DÙNG / MỞ 8 CHÌA KHÓA RAID TRONG TÚI ĐỒ ===")
        self.open_bag_consumables()
        time.sleep(0.5)

        keys_list = [
            ("key_l8", "Chìa L8"),
            ("key_t8", "Chìa T8"),
            ("key_s8", "Chìa S8"),
            ("key_h4", "Chìa H4"),
            ("key_k8", "Chìa K8"),
            ("key_d8", "Chìa D8"),
            ("key_q8", "Chìa Q8"),
            ("key_v8", "Chìa V8"),
        ]

        for k_id, k_name in keys_list:
            self.check_hotkeys()
            cnt = 3
            if keys_map:
                short_k = k_id.replace("key_", "")
                if k_id in keys_map:
                    try:
                        cnt = int(keys_map[k_id])
                    except Exception:
                        cnt = 3
                elif short_k in keys_map:
                    try:
                        cnt = int(keys_map[short_k])
                    except Exception:
                        cnt = 3

            if cnt <= 0:
                continue

            self.log(f"\n-> Kiểm tra [{k_name}] (mục tiêu mở: {cnt} lần)...")
            # Đảm bảo danh sách ở đầu trang
            self.click_coord("tab_tieu_hao", delay=0.8, move_wait=0.20)

            # Quét tìm ô chìa khóa
            found, kx, ky, score = self.find_template(k_id, bbox=(960, 100, 1360, 710), threshold=0.65)
            if not found:
                # Cuộn nhẹ chuột xuống tìm tiếp
                self.force_foreground()
                win32api.SetCursorPos((1150, 400))
                for _ in range(5):
                    win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, -120, 0)
                    time.sleep(0.04)
                time.sleep(0.5)
                found, kx, ky, score = self.find_template(k_id, bbox=(960, 100, 1360, 710), threshold=0.65)

            if not found:
                self.log(f"   [!] Không thấy [{k_name}] trong Túi Đồ (score={score:.2f}). Bỏ qua loại chìa này.")
                continue

            self.log(f"   -> Tìm thấy [{k_name}] tại ({kx}, {ky}) (score={score:.2f})")

            # Mở cnt lần (màn hình Túi Đồ giữ nguyên, không đóng mở lại)
            for open_idx in range(cnt):
                self.check_hotkeys()
                self.log(f"   + Lần {open_idx + 1}/{cnt}: Chọn [{k_name}] ({kx}, {ky})...")
                self.click(kx, ky, delay=0.7, move_wait=0.20, label=f"Chọn {k_name}")

                # 1. Bấm nút [DÙNG] trong tooltip bên trái
                used = self._click_dung_button(kx, delay=1.0, label=f"Bấm DÙNG {k_name} ({open_idx+1}/{cnt})")
                if not used:
                    self.log(f"   [!] Thử click lại ô ({kx}, {ky})...")
                    self.click(kx, ky, delay=0.7, move_wait=0.20, label=f"Chọn lại {k_name}")
                    used = self._click_dung_button(kx, delay=1.0, label=f"Bấm DÙNG lại {k_name}")
                    if not used:
                        self.log(f"   [!] Không tìm thấy nút [DÙNG]. Dừng mở chìa này.")
                        break

                # 2. Bấm nút [Xác nhận dùng chìa khóa] tại tọa độ (872, 525)
                self.log(f"   + Bấm [Xác nhận dùng chìa khóa] (872, 525)...")
                self.click_coord("xac_nhan_dung_chia", delay=1.0, move_wait=0.25)

                # 3. Đợi khoảng 5s cho game hoàn thành hiệu ứng nhận thưởng
                self.log("   + Đang chờ 5s hiệu ứng nhận thưởng...")
                for _ in range(10):
                    self.check_hotkeys()
                    time.sleep(0.5)

                # 4. Tap chuột xuống cuối giữa game (683, 700) để bỏ qua/nhận thưởng
                self.log("   + Tap chuột xuống cuối giữa game (683, 700) để bỏ qua bảng thưởng...")
                self.click(683, 700, delay=1.0, move_wait=0.15, label="Tap cuối giữa game bỏ qua thưởng")

                # Túi Đồ vẫn giữ nguyên, tiếp tục lượt tiếp theo mà không bấm B hay ESC
                time.sleep(0.5)

            time.sleep(0.4)

        # Thoát Túi Đồ về Sảnh
        self.log("\n-> Đã hoàn thành mở chìa khóa, đóng Túi Đồ về Sảnh...")
        self.close_bag()
        self.log("[OK] Hoàn tất tiến trình Dùng / Mở Chìa Khóa Raid!")
        return True

    def run_use_ve_sap(self):
        self.log("\n--- DÙNG VÉ SẠP BẤT NGỜ TRONG TÚI ĐỒ ---")
        self.open_bag_consumables()
        found, x, y, score = self.find_template("ve_sap", bbox=(960, 100, 1360, 710), threshold=0.65)
        if not found:
            self.log(f"-> Không tìm thấy [Vé Sạp Bất Ngờ] trong túi (score={score:.2f}).")
            self.close_bag()
            return False

        self.log(f"-> Tìm thấy Vé Sạp tại ({x}, {y}) (score={score:.2f})")
        self.click(x, y, delay=0.8, label="Chọn Vé Sạp")

        # Bước bắt buộc: Bấm nút [DÙNG] để mở giao diện 3 lá bài Sạp Bất Ngờ
        if not self._click_dung_button(x, delay=2.0, label="Bấm Dùng Vé Sạp"):
            self.click(x, y, delay=0.8, label="Chọn lại Vé Sạp")
            if not self._click_dung_button(x, delay=2.0, label="Bấm Dùng Vé Sạp"):
                self.close_bag()
                return False

        # Chọn 1 trong 3 lá bài (mặc định lá giữa: 707, 577)
        self.log("-> Giao diện 3 lá bài Sạp Bất Ngờ: Chọn lá bài ở giữa (707, 577)...")
        self.click(707, 577, delay=1.8, move_wait=0.25, label="Chọn lá bài Sạp")

        # Kiểm tra nút [CHIA SẺ]; nếu đang chờ hoạt ảnh lật bài thì tap bỏ qua hoạt ảnh
        found_cs, sx, sy, _ = self.find_template("btn_chia_se", bbox=(700, 450, 1200, 750), threshold=0.65)
        if not found_cs:
            self.click(683, 555, delay=1.5, move_wait=0.15, label="Mở hoạt ảnh bài Sạp")
            for _ in range(4):
                found_cs, sx, sy, _ = self.find_template("btn_chia_se", bbox=(700, 450, 1200, 750), threshold=0.65)
                if found_cs:
                    break
                time.sleep(0.4)

        if not found_cs:
            sx, sy = 970, 639

        self.log(f"-> Bấm nút [CHIA SẺ] tại ({sx}, {sy})...")
        self.click(sx, sy, delay=1.5, move_wait=0.25, label="Bấm Chia Sẻ Sạp")

        # Tắt Sạp Bất Ngờ bằng ESC (xử lý popup chia sẻ nếu có rồi thoát hẳn bảng Hoạt Động)
        self.press_esc(delay=1.2)
        still_in_sap, _, _, _ = self.find_template("btn_chia_se", bbox=(700, 450, 1200, 750), threshold=0.65)
        if still_in_sap:
            self.press_esc(delay=1.2)

        bag_open, _, _, _ = self.find_template("btn_kho_bag", bbox=(950, 660, 1220, 768), threshold=0.70)
        if bag_open:
            self.close_bag()

        self.log("[OK] Đã thực hiện xong Dùng Vé Sạp Bất Ngờ!")
        return True

    def run_use_ve_mat(self, ticket_count=5):
        mode_desc = f"{ticket_count} vé (bấm từng lần)" if ticket_count > 0 else "nhấn giữ 3.5s đặt hết"
        self.log(f"\n--- DÙNG VÉ SỐ (VÉ MẬT THẤT LẠC: {mode_desc}) ---")
        self.open_bag_consumables()
        found, x, y, score = self.find_template("ve_mat", bbox=(960, 100, 1360, 710), threshold=0.65)
        if not found:
            self.log(f"-> Không tìm thấy [Vé Mật Thất Lạc] trong túi (score={score:.2f}).")
            self.close_bag()
            return False

        self.log(f"-> Tìm thấy Vé Mật tại ({x}, {y}) (score={score:.2f})")
        self.click(x, y, delay=0.8, label="Chọn Vé Mật")

        # Bước bắt buộc: Bấm nút [DÙNG] để mở bảng Mất Vé Mật
        if not self._click_dung_button(x, delay=1.8, label="Bấm Dùng Vé Mật"):
            self.click(x, y, delay=0.8, label="Chọn lại Vé Mật")
            if not self._click_dung_button(x, delay=1.8, label="Bấm Dùng Vé Mật"):
                self.close_bag()
                return False

        vx, vy = self._find_dat_ve_button()
        if ticket_count > 0:
            self.log(f"-> Bấm đúng {ticket_count} lần vào nút vàng [NHẤN GIỮ ĐỂ ĐẶT] ({vx}, {vy})...")
            self.spam_click(vx, vy, count=ticket_count, interval=0.15, label=f"Đặt {ticket_count} Vé Số")
            time.sleep(0.8)
        else:
            self.log(f"-> Nhấn giữ chuột 3.5s tại [NHẤN GIỮ ĐỂ ĐẶT] ({vx}, {vy}) để đặt hết Vé Mật...")
            self.force_foreground()
            win32api.SetCursorPos((vx, vy))
            pydirectinput.moveTo(vx, vy)
            time.sleep(0.15)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            try:
                for _ in range(7):
                    self.check_hotkeys()
                    time.sleep(0.5)
            finally:
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(1.0)

        # Tắt bảng sử dụng vé bằng ESC rồi bấm B để tắt Túi Đồ / Kho Đồ
        self.log("-> Bấm ESC tắt bảng Vé Mật rồi bấm B tắt Túi Đồ...")
        self.press_esc(delay=1.2)
        self.close_bag()
        self.log("[OK] Đã hoàn tất Đặt Vé Mật Thất Lạc!")
        return True

    def run_use_raid_key(self, key_id, key_name, count=3):
        self.log(f"\n--- SỬ DỤNG CHÌA KHÓA: {key_name} ({count} lần) ---")
        self.open_bag_consumables()
        for attempt in range(1, count + 1):
            found, x, y, score = self.find_template(key_id, bbox=(960, 100, 1360, 710), threshold=0.65)
            if not found:
                self.log(f"-> Chưa có [{key_name}] trong túi (score={score:.2f}). Ngưng.")
                break

            self.log(f"-> Lần {attempt}/{count}: Click [{key_name}] tại ({x}, {y})")
            self.click(x, y, delay=0.8, label=key_name)

            if not self._click_dung_button(x, delay=1.5, label=f"Dùng {key_name}"):
                break

            self.click(683, 700, delay=1.0, label="Tắt bảng thưởng")

        self.close_bag()
        self.log(f"[OK] Đã xử lý xong {key_name}!")

    # --------------------------------------------------------------------------
    # CÁC TÁC VỤ DAILY CHUẨN XÁC 100% (TUYỆT ĐỐI BỎ TÁCH ĐỒ)
    # --------------------------------------------------------------------------
    def run_daily_phuc_loi(self):
        self.log("\n--- DAILY 1: PHÚC LỢI NGÀY ---")
        self.force_foreground()
        time.sleep(0.4)
        self.click_coord("btn_cua_hang", delay=2.2, move_wait=0.30, clicks=1)
        self.click_coord("tab_goi_qua", delay=1.8, move_wait=0.30, clicks=1)
        self.click_coord("tab_goi_tuan", delay=1.8, move_wait=0.30, clicks=1)
        self.click_coord("btn_phuc_loi_ngay", delay=1.8, move_wait=0.30, clicks=1)
        # Tap thêm 1 lần nữa vào tọa độ nhận phúc lợi ngày để tắt bảng quà trước khi bấm ESC thoát Cửa Hàng
        self.click_coord("btn_phuc_loi_ngay", delay=1.2, move_wait=0.25, clicks=1)
        # Đóng Cửa Hàng về Sảnh: Bấm ESC ĐÚNG 1 LẦN (KHÔNG bấm thừa lần 2 gây bật menu hệ thống sảnh)
        self.press_esc(delay=1.6)
        self.log("[OK] Đã nhận xong Phúc Lợi Ngày!")

    def run_daily_pin(self):
        self.log("\n--- DAILY 2: DÙNG PIN THỂ LỰC ---")
        self.force_foreground()
        time.sleep(0.4)
        self.click_coord("btn_pin_2", delay=1.8, move_wait=0.30, clicks=1)
        self.click_coord("btn_dung_pin", delay=1.4, move_wait=0.28, clicks=1)
        self.click_coord("btn_dung_pin", delay=1.4, move_wait=0.25, clicks=1)
        # Đóng popup Pin bằng nút [X] (1005, 213) để KHÔNG bấm phím ESC tại Sảnh
        self.click_coord("btn_nut_tat", delay=1.5, move_wait=0.28, clicks=1)
        self.log("[OK] Đã dùng Pin thể lực xong!")

    def run_daily_ham_doi(self):
        self.log("\n--- DAILY 3: ĐIỂM DANH HẠM ĐỘI ---")
        self.force_foreground()
        time.sleep(0.4)
        # Bước 1: Mở menu (CHỈ CLICK 1 LẦN DUY NHẤT, chờ 2.0s để menu trượt ra hoàn tất)
        self.click_coord("btn_menu", delay=2.0, move_wait=0.30, clicks=1)
        # Bước 2: Bấm Hạm Đội
        self.click_coord("btn_ham_doi", delay=2.2, move_wait=0.30, clicks=1)
        # Bước 3: Mở bảng điểm danh
        self.click_coord("icon_check_in_ham", delay=1.8, move_wait=0.28, clicks=1)
        # Bước 4: Điểm danh miễn phí
        self.click_coord("btn_checkin_mien_phi", delay=1.6, move_wait=0.28, clicks=1)
        # Bước 5: Đóng popup điểm danh bằng nút [X] (1164, 172)
        self.spam_click(COORDS["btn_thoat_diem_danh"][0], COORDS["btn_thoat_diem_danh"][1], count=3, interval=0.25, label="Thoát điểm danh")
        time.sleep(0.7)
        # Bước 6: Thoát Hạm Đội về Sảnh (bấm ESC ĐÚNG 1 LẦN)
        self.press_esc(delay=1.6)
        self.log("[OK] Đã điểm danh Hạm Đội xong!")

    def run_daily_thu(self):
        self.log("\n--- DAILY 4: NHẬN THƯ ---")
        self.force_foreground()
        time.sleep(0.4)
        # Bước 1: Mở menu (CHỈ CLICK 1 LẦN DUY NHẤT, chờ 2.0s để thanh menu trượt ra hoàn tất)
        self.click_coord("btn_menu", delay=2.0, move_wait=0.30, clicks=1)
        # Bước 2: Click btn_thu (1336, 621)
        self.click_coord("btn_thu", delay=2.0, move_wait=0.30, clicks=1)
        # Bước 3: Click btn_nhan_thu (330, 728) nhận toàn bộ thư
        self.click_coord("btn_nhan_thu", delay=1.8, move_wait=0.28, clicks=1)
        # Bước 4: Đóng popup nhận thư
        self.spam_click(COORDS["btn_close_popup"][0], COORDS["btn_close_popup"][1], count=3, interval=0.25, label="Đóng popup thư")
        time.sleep(0.7)
        # Bước 5: Thoát Hòm Thư về Sảnh (bấm ESC ĐÚNG 1 LẦN)
        self.press_esc(delay=1.6)
        self.log("[OK] Đã nhận toàn bộ Thư xong!")

    def run_daily_kho(self):
        self.log("\n--- DAILY 5: KHO (NẠP VÀNG & GỘP ĐỒ) ---")
        self.force_foreground()
        time.sleep(0.4)
        self.log("-> Bước 1: Bấm phím B để mở Túi Đồ...")
        self.press_key('b', hold=0.18, delay=2.0)
        self.log("-> Bước 2: Bấm nút [Kho] (1064, 748) trong Túi Đồ...")
        self.click_coord("btn_kho", delay=2.0, move_wait=0.30, clicks=1)
        self.log("-> Bước 3: Bấm [Nạp Vàng]...")
        self.click_coord("btn_nap_vang", delay=1.6, move_wait=0.28, clicks=1)
        self.spam_click(COORDS["btn_nap_vang_thuong"][0], COORDS["btn_nap_vang_thuong"][1], count=4, interval=0.22, label="Nạp vàng thường")
        self.spam_click(COORDS["btn_nap_vang_khoa"][0], COORDS["btn_nap_vang_khoa"][1], count=4, interval=0.22, label="Nạp vàng khóa")
        self.click_coord("btn_cho_vao", delay=1.6, move_wait=0.28, clicks=1)
        self.click_coord("btn_cong_don_nhanh", delay=1.6, move_wait=0.28, clicks=1)
        self.click_coord("btn_kho_tai_khoan", delay=1.6, move_wait=0.28, clicks=1)
        self.click_coord("btn_cong_don_nhanh", delay=1.6, move_wait=0.28, clicks=1)
        # Sau khi nạp xong thì bấm B 1 lần để thoát khỏi túi đồ và kho đồ về sảnh
        time.sleep(0.5)
        self.log("-> Bấm phím B 1 lần để thoát khỏi Túi Đồ & Kho Đồ về Sảnh...")
        self.press_key('b', hold=0.18, delay=1.8)
        self.log("[OK] Đã Nạp Vàng & Gộp Kho xong!")

    def run_daily_so_tay(self):
        self.log("\n--- DAILY 6: QUÀ SỔ TAY TIẾN ĐỘ ---")
        self.force_foreground()
        time.sleep(0.4)
        self.click_coord("icon_so_tay", delay=2.0, move_wait=0.30, clicks=1)
        self.spam_click(COORDS["btn_tui_qua_so_tay"][0], COORDS["btn_tui_qua_so_tay"][1], count=12, interval=0.16, label="Túi quà Sổ tay")
        time.sleep(0.6)
        # Bỏ mục nhận quà 100 theo yêu cầu: Chỉ nhận mốc 20, 60, 80
        for moc in ["btn_qua_20", "btn_qua_60", "btn_qua_80"]:
            self.click_coord(moc, delay=1.2, move_wait=0.28, clicks=1)
        time.sleep(0.6)
        # Sau khi nhận xong thì tắt sổ bằng nút "btn_thoat_so": (37, 64)
        self.log("-> Tắt Sổ Tay bằng nút [btn_thoat_so] (37, 64)...")
        self.click_coord("btn_thoat_so", delay=1.5, move_wait=0.28, clicks=1)
        time.sleep(0.4)
        # Bấm thêm 1 lần dự phòng để đảm bảo thoát hẳn về sảnh
        self.click_coord("btn_thoat_so", delay=1.6, move_wait=0.25, clicks=1)
        self.log("[OK] Đã nhận Quà Sổ Tay và tắt sổ về sảnh thành công!")

    def run_daily_gui_ban_vang(self, sell_times=8, gold_amount="50K Vàng"):
        """
        DAILY 10: GỬI BÁN VÀNG:
        1. Rút vàng thường từ Kho -> Thoát về sảnh (B)
        2. Mở Menu (ESC) -> Gửi Bán -> Chọn tab Bán Vàng (1 lần) -> Lặp 8 lần (Vàng Gửi Bán -> Xác Nhận) -> ESC về sảnh
        3. Mở lại Kho -> Chỉ nạp lại Vàng Thường còn dư -> Thoát về sảnh (B)
        """
        self.log(f"\n--- DAILY 10: GỬI BÁN VÀNG (RÚT KHO -> GỬI BÁN x{sell_times} -> NẠP LẠI VÀNG THƯỜNG) ---")
        self.force_foreground()
        time.sleep(0.4)

        # 1. Mở Túi Đồ (B) -> Kho -> Rút Vàng -> Rút Vàng Thường -> Xác Nhận Rút -> Thoát (B)
        self.log("-> Bước 1: Bấm phím B để mở Túi Đồ...")
        self.press_key('b', hold=0.18, delay=2.0)
        self.log("-> Bước 2: Bấm nút [Kho] (1064, 748)...")
        self.click_coord("btn_kho", delay=2.0, move_wait=0.30, clicks=1)
        self.log("-> Bước 3: Bấm nút [Rút Vàng] (860, 752)...")
        self.click_coord("btn_rut_vang", delay=1.6, move_wait=0.28, clicks=1)
        self.log("-> Bước 4: Bấm [Rút Vàng Thường] (820, 360)...")
        self.spam_click(COORDS["btn_nap_vang_thuong"][0], COORDS["btn_nap_vang_thuong"][1], count=4, interval=0.22, label="Rút vàng thường")
        self.log("-> Bước 5: Bấm [Xác Nhận Rút] (763, 521)...")
        self.click_coord("btn_cho_vao", delay=1.6, move_wait=0.28, clicks=1)
        time.sleep(0.5)
        self.log("-> Bước 6: Bấm phím B thoát Túi Đồ & Kho về Sảnh...")
        self.press_key('b', hold=0.18, delay=1.8)

        # 2. Bấm ESC mở Menu -> Chọn Gửi Bán -> Chọn tab Bán Vàng (1 lần) -> Lặp 8 lần (Vàng Gửi Bán -> Xác Nhận) -> ESC về sảnh
        self.log("-> Bước 7: Bấm ESC mở Menu...")
        self.press_esc(delay=1.8)
        self.log("-> Bước 8: Chọn mục [Gửi Bán] (1235, 401)...")
        self.click_coord("btn_gui_ban", delay=2.0, move_wait=0.28, clicks=1)
        self.log("-> Bước 9: Chọn tab [Bán Vàng] (661, 116)...")
        self.click_coord("tab_ban_vang", delay=1.6, move_wait=0.25, clicks=1)

        gold_sell_coords = {
            "50K Vàng": (1110, 283),
            "100K Vàng": (1110, 337),
            "500K Vàng": (1110, 391),
            "1M Vàng": (1110, 446),
            "5 Triệu Vàng": (1110, 500),
            "10M Vàng": (1110, 555),
        }
        chosen_amount = gold_amount if gold_amount in gold_sell_coords else "50K Vàng"
        opt_x, opt_y = gold_sell_coords[chosen_amount]
        self.log(f"-> Bước 9b: Mở dropdown chọn số lượng vàng (1110, 236) -> Chọn [{chosen_amount}] ({opt_x}, {opt_y})...")
        self.click(1110, 236, delay=0.8, move_wait=0.22, label="dropdown_gold_amount", clicks=1)
        self.click(opt_x, opt_y, delay=0.8, move_wait=0.22, label=f"gold_amount_{chosen_amount}", clicks=1)

        for idx in range(1, sell_times + 1):
            self.check_hotkeys()
            self.log(f"-> Bước 10 [Lần {idx}/{sell_times}]: Bấm [Vàng Gửi Bán] -> [Xác Nhận Bán Vàng]...")
            self.click_coord("btn_vang_gui_ban", delay=1.2, move_wait=0.25, clicks=1)
            self.click_coord("btn_xac_nhan_ban_vang", delay=1.5, move_wait=0.25, clicks=1)

        time.sleep(0.5)
        self.log("-> Bước 11: Bấm ESC tắt giao diện Gửi Bán về Sảnh...")
        self.press_esc(delay=1.6)

        # 3. Mở lại Kho -> Chỉ nạp lại Vàng Thường còn dư -> Thoát về sảnh (B)
        self.log("-> Bước 12: Bấm phím B mở lại Túi Đồ...")
        self.press_key('b', hold=0.18, delay=2.0)
        self.log("-> Bước 13: Bấm nút [Kho] (1064, 748)...")
        self.click_coord("btn_kho", delay=2.0, move_wait=0.30, clicks=1)
        self.log("-> Bước 14: Bấm nút [Nạp Vàng] (667, 749)...")
        self.click_coord("btn_nap_vang", delay=1.6, move_wait=0.28, clicks=1)
        self.log("-> Bước 15: Chỉ bấm [Nạp Vàng Thường] (820, 360)...")
        self.spam_click(COORDS["btn_nap_vang_thuong"][0], COORDS["btn_nap_vang_thuong"][1], count=4, interval=0.22, label="Nạp lại vàng thường")
        self.log("-> Bước 16: Bấm [Cho Vào] xác nhận nạp (763, 521)...")
        self.click_coord("btn_cho_vao", delay=1.6, move_wait=0.28, clicks=1)
        time.sleep(0.5)
        self.log("-> Bước 17: Bấm phím B thoát Túi Đồ & Kho về Sảnh...")
        self.press_key('b', hold=0.18, delay=1.8)
        self.log(f"[OK] Đã hoàn thành Gửi Bán Vàng (x{sell_times}) & nạp lại vàng thường vào Kho!")

    def _find_and_click_shop_permit(self, tpl_name, label, max_scrolls=6, threshold=0.68):
        """Tìm thẻ Giấy Phép trong Cửa Hàng bằng nhận diện hình ảnh đa tỷ lệ (tự cuộn chuột xuống nếu chưa thấy) và click chọn."""
        shop_bbox = (180, 130, 1360, 760)
        for scroll_idx in range(max_scrolls + 1):
            self.check_hotkeys()
            self.force_foreground()
            found, cx, cy, score, scale = self.find_template_multiscale(tpl_name, bbox=shop_bbox, threshold=threshold)
            if found:
                click_y = min(cy + 22, 725)
                self.log(f"-> [OK] Đã tìm thấy [{label}] tại ({cx}, {click_y}) (độ khớp {score:.2f}, tỷ lệ {scale:.2f}x)!")
                self.click(cx, click_y, delay=1.4, move_wait=0.25, label=f"Chọn {label}")
                return True

            if scroll_idx < max_scrolls:
                self.log(f"-> Chưa thấy [{label}] (score {score:.2f} @ {scale:.2f}x), kéo cuộn xuống tìm lần {scroll_idx + 1}/{max_scrolls}...")
                self.mouse_drag(start_x=720, start_y=520, end_x=720, end_y=340, steps=12, step_delay=0.02, post_wait=0.25, label="Kéo cuộn Shop")
                win32api.SetCursorPos((720, 450))
                pydirectinput.moveTo(720, 450)
                time.sleep(0.1)
                for _ in range(3):
                    self.check_hotkeys()
                    win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, -120, 0)
                    time.sleep(0.05)
                time.sleep(0.55)

        self.log(f"[!] Không tìm thấy [{label}] trong Cửa Hàng Hạm Đội sau {max_scrolls} lần cuộn.")
        return False

    def run_daily_mua_giay_phep(self, cp_qty=35, nt_qty=28):
        """
        DAILY 11: MUA GIẤY PHÉP CHINH PHẠT (Săn Bắt x35) & NGỤC TỐI (Truy Lùng x28):
        1. Vào Cửa Hàng (1155, 86) -> Đổi Điểm (96, 562) -> Đổi Hạm Đội (836, 125)
        2. Tìm bằng hình ảnh Giấy Phép Chinh Phạt -> Mua x35 (1221, 666) -> Mua -> Xác Nhận -> ESC 1 lần
        3. Lướt chuột tìm bằng hình ảnh Giấy Phép Ngục Tối -> Mua x28 (1221, 666) -> Mua -> Xác Nhận -> ESC 2 lần thoát
        """
        self.log(f"\n--- DAILY 11: MUA GIẤY PHÉP (CHINH PHẠT x{cp_qty} & NGỤC TỐI x{nt_qty}) ---")
        self.force_foreground()
        time.sleep(0.4)

        self.log("-> Bước 1: Mở Cửa Hàng (1155, 86)...")
        self.click_coord("btn_cua_hang", delay=2.2, move_wait=0.30)
        self.log("-> Bước 2: Bấm mục [Đổi Điểm] (96, 562)...")
        self.click_coord("btn_doi_diem", delay=1.8, move_wait=0.28)
        self.log("-> Bước 3: Bấm tab [Đổi Hạm Đội] (836, 125)...")
        self.click_coord("tab_doi_ham_doi", delay=1.8, move_wait=0.28)

        # Mua Giấy Phép Chinh Phạt (Giấy Phép Săn Bắt x35)
        if self._find_and_click_shop_permit("giay_phep_cp", "Giấy Phép Chinh Phạt (Săn Bắt)", max_scrolls=5, threshold=0.68):
            self.log(f"   + Bấm [+] tăng số lượng Vé Chinh Phạt ({cp_qty} lần) tại (1220, 662)...")
            self.spam_click(COORDS["btn_tang_ve_phep"][0], COORDS["btn_tang_ve_phep"][1], count=cp_qty, interval=0.06, label="Tăng SL Vé CP")
            time.sleep(0.35)
            self.log("   + Bấm [Mua] (1118, 736)...")
            self.click_coord("btn_mua_giay_phep", delay=1.5, move_wait=0.22)
            self.log("   + Bấm [Xác Nhận] (891, 524)...")
            self.click_coord("btn_xac_nhan_mua_hop", delay=1.8, move_wait=0.25)
            self.log("   + Bấm ESC 1 lần đóng bảng mua Vé Chinh Phạt...")
            self.press_esc(delay=1.5)
            time.sleep(0.4)

        # Lướt chuột tìm & Mua Giấy Phép Ngục Tối (Hợp Đồng Truy Lùng x28)
        if self._find_and_click_shop_permit("giay_phep_nt", "Giấy Phép Ngục Tối (Truy Lùng)", max_scrolls=7, threshold=0.68):
            self.log(f"   + Bấm [+] tăng số lượng Vé Ngục Tối ({nt_qty} lần) tại (1220, 662)...")
            self.spam_click(COORDS["btn_tang_ve_phep"][0], COORDS["btn_tang_ve_phep"][1], count=nt_qty, interval=0.06, label="Tăng SL Vé Ngục")
            time.sleep(0.35)
            self.log("   + Bấm [Mua] (1118, 736)...")
            self.click_coord("btn_mua_giay_phep", delay=1.5, move_wait=0.22)
            self.log("   + Bấm [Xác Nhận] (891, 524)...")
            self.click_coord("btn_xac_nhan_mua_hop", delay=1.8, move_wait=0.25)

        # Bấm ESC 2 lần để thoát hẳn Cửa Hàng về Sảnh
        self.log("-> Bấm ESC 2 lần thoát hẳn Cửa Hàng về Sảnh...")
        time.sleep(0.4)
        self.press_esc(delay=1.2)
        self.press_esc(delay=1.6)
        self.log(f"[OK] Đã hoàn thành Mua Giấy Phép (Chinh Phạt x{cp_qty} & Ngục Tối x{nt_qty})!")

    # --------------------------------------------------------------------------
    # BẢN ĐỒ THÔNG MINH & DI CHUYỂN TỚI THƯƠNG HỘI (GULRAD)
    # --------------------------------------------------------------------------
    def get_screen_pixel_rgb(self, x, y):
        """Lấy màu RGB tại tọa độ (x, y) trên màn hình game 1366x768."""
        img = self.capture_screen((x, y, x + 1, y + 1))
        if img is None or img.size == 0:
            return None
        b, g, r = img[0, 0]
        return (int(r), int(g), int(b))

    def is_local_map_open(self):
        """
        Phân biệt Map Khu Vực (ngoài trời) vs Map Thế Giới (trong Quán Bar):
        - Tại (100, 300) cột trái: Map Khu Vực tối sẫm (RGB < 90), Map Thế Giới sáng kem (> 180).
        - Tại (1178, 714) nút Map Thế Giới: Map Khu Vực tối sẫm (RGB < 100).
        """
        rgb_left = self.get_screen_pixel_rgb(100, 300)
        if rgb_left and rgb_left[0] < 90 and rgb_left[1] < 90 and rgb_left[2] < 90:
            return True
        rgb_btn = self.get_screen_pixel_rgb(1178, 714)
        if rgb_btn and rgb_btn[0] < 100 and rgb_btn[1] < 100 and rgb_btn[2] < 100:
            return True
        return False

    def is_world_map_open(self):
        """Kiểm tra Bản Đồ Thế Giới có đang mở (nền sáng trắng/kem tại góc trên trái & dưới phải)."""
        rgb_left = self.get_screen_pixel_rgb(100, 300)
        rgb_btn = self.get_screen_pixel_rgb(1178, 714)
        left_bright = bool(rgb_left and rgb_left[0] > 165 and rgb_left[1] > 165 and rgb_left[2] > 155)
        btn_bright = bool(rgb_btn and rgb_btn[0] > 165 and rgb_btn[1] > 165 and rgb_btn[2] > 155)
        return left_bright and btn_bright

    def _sleep_hotkeys(self, seconds):
        t0 = time.time()
        while time.time() - t0 < seconds:
            self.check_hotkeys()
            time.sleep(0.1)

    def go_to_mien_hu_khong(self):
        """
        Cơ cấu mở Map thông minh đưa nhân vật về Miền Hư Không:
        - Bấm phím M -> kiểm tra Map Khu Vực hay Map Thế Giới:
          + Nếu Map Khu Vực: bấm [Map Thế Giới] (1178, 714) -> bấm [Miền Hư Không] (485, 561).
          + Nếu Map Thế Giới (trong Quán Bar): bấm thẳng [Miền Hư Không] (485, 561).
        - Nếu đang ở sẵn Miền Hư Không (map không tự đóng sau khi bấm) -> bấm (37, 64) đóng map an toàn.
        - Nếu chuyển cảnh -> chờ load map ổn định.
        """
        self.log("-> [Bước 1 - Map] Bấm phím [M] mở Bản Đồ kiểm tra vị trí...")
        self.force_foreground()
        self.press_key('m', hold=0.20, delay=2.2)

        if self.is_local_map_open():
            self.log("-> Phát hiện Map Khu Vực (ngoài trời) -> Bấm [Map Thế Giới] (1178, 714)...")
            self.click_coord("btn_map_the_gioi", delay=2.2, move_wait=0.30)
        else:
            self.log("-> Phát hiện Map Thế Giới đã mở sẵn (trong Quán Bar)!")

        self.log("-> Bấm chọn khu vực [Miền Hư Không] (485, 561)...")
        self.click_coord("mien_hu_khong", delay=2.2, move_wait=0.30)

        # Nếu đang đứng sẵn ở Miền Hư Không thì Bản Đồ Thế Giới vẫn còn mở trên màn hình -> đóng map lại
        if self.is_world_map_open():
            self.log("-> Nhân vật đã đứng sẵn ở [Miền Hư Không] -> Đóng Bản Đồ (37, 64)...")
            self.click_coord("btn_thoat_so", delay=1.8, move_wait=0.25)
            # Nếu vẫn còn màn hình Map Khu Vực ở dưới thì đóng thêm 1 lần
            if self.is_local_map_open():
                self.click_coord("btn_thoat_so", delay=1.5, move_wait=0.25)
        else:
            self.log("-> Đang dịch chuyển về [Miền Hư Không] (Mắt Thần Sảnh chờ load xong)...")
            self.wait_for_lobby_loaded(min_wait=2.5, timeout=22.0, stable_hits=2, post_buffer=0.8)
            self.force_foreground()
            self.press_key('space', hold=0.10, delay=0.40)
            self.check_and_close_popups()

    def find_nhan_finni_tab(self, threshold=0.74):
        """
        Tìm mục [Nhận Finni] ở cột trái bảng Phúc Lợi bằng nhận diện hình ảnh đa tỷ lệ.
        Hỗ trợ cả 2 trạng thái: đã chọn (chữ đen nền trắng) & chưa chọn (chữ trắng nền xanh).
        """
        tpl = self.templates.get("nhan_finni")
        if tpl is None:
            self.log("[!] Thiếu template hình ảnh 'nhan_finni'!")
            return False, 0, 0, 0.0

        bbox = (30, 160, 310, 640)
        screen = self.capture_screen(bbox)
        if screen is None or screen.size == 0:
            return False, 0, 0, 0.0

        scr_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
        tpl_inv = 255 - tpl_gray
        sh, sw = scr_gray.shape[:2]
        th, tw = tpl_gray.shape[:2]

        best_score = -1.0
        best_cx, best_cy = 0, 0
        best_mode = "normal"

        for mode_name, cur_tpl in (("selected", tpl_gray), ("unselected", tpl_inv)):
            for sc in np.arange(0.60, 1.24, 0.04):
                nw = max(12, int(tw * sc))
                nh = max(8, int(th * sc))
                if nw >= sw or nh >= sh:
                    continue
                resized = cv2.resize(cur_tpl, (nw, nh), interpolation=cv2.INTER_AREA if sc < 1.0 else cv2.INTER_LINEAR)
                res = cv2.matchTemplate(scr_gray, resized, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                if max_val > best_score:
                    best_score = float(max_val)
                    best_cx = bbox[0] + max_loc[0] + nw // 2
                    best_cy = bbox[1] + max_loc[1] + nh // 2
                    best_mode = mode_name

        if best_score >= threshold:
            self.log(f"-> [OK] Tìm thấy mục [Nhận Finni] ({best_mode}) tại ({best_cx}, {best_cy}) (độ khớp {best_score:.2f})!")
            return True, best_cx, best_cy, best_score

        self.log(f"[!] Chưa thấy mục [Nhận Finni] (max score {best_score:.2f} < {threshold}).")
        return False, 0, 0, best_score

    def _teleport_to_thuong_hoi_via_finni(self, pass_idx=1, wait_after=5.0):
        """Mở Phúc Lợi -> Tìm ảnh Nhận Finni -> Bấm Like hiện tại -> Xác nhận đến Thương Hội."""
        self.log(f"\n-> [Thương Hội - Lần {pass_idx}/2] Mở Phúc Lợi (1090, 82)...")
        self.click_coord("btn_phuc_loi_sanh", delay=2.0, move_wait=0.28)

        found, fx, fy, _ = self.find_nhan_finni_tab(threshold=0.74)
        if not found:
            # Thử cuộn nhẹ cột trái xuống nếu mục Nhận Finni nằm khuất phía dưới
            self.log("-> Thử kéo cột trái Phúc Lợi xuống tìm [Nhận Finni]...")
            self.mouse_drag(150, 520, 150, 260, steps=12, step_delay=0.02, post_wait=0.5, label="Kéo cột Phúc Lợi")
            found, fx, fy, _ = self.find_nhan_finni_tab(threshold=0.74)

        if not found:
            self.log(f"[!] Không tìm thấy mục [Nhận Finni] ở Lần {pass_idx}. Thoát bảng Phúc Lợi...")
            self.press_esc(delay=1.2)
            return False

        self.click(fx, fy, delay=1.5, move_wait=0.25, label="Chọn Nhận Finni")
        self.log("-> Bấm [Like hiện tại] (1198, 522)...")
        self.click_coord("btn_like_hien_tai", delay=1.5, move_wait=0.25)
        self.log("-> Bấm [Xác nhận đến Thương Hội] (876, 520)...")
        self.click_coord("btn_xac_nhan_thuong_hoi", delay=0.5, move_wait=0.25)
        self.log(f"-> Chờ dịch chuyển & xoay camera ổn định ({wait_after:.1f}s)...")
        self._sleep_hotkeys(wait_after)
        return True

    def run_move_to_thuong_hoi(self, max_run_seconds=15.0):
        """
        Quy trình di chuyển tới NPC Gulrad & mở Sạp Thương Hội:
        1. Mở Map thông minh đưa nhân vật về Miền Hư Không.
        2. Phúc Lợi (1090, 82) -> tìm ảnh Nhận Finni -> Like hiện tại (1198, 522) -> Xác nhận (876, 520) [Lần 1 - chờ 10s].
        3. Lặp lại bước 2 thêm 1 lần nữa [Lần 2] để xoay thẳng camera hướng trực tiếp về Thương Hội.
        4. Bỏ Shift, chỉ giữ W đi thẳng, vừa đi vừa tap F liên tục cho tới khi xuất hiện
           bảng tương tác Gulrad (nhận diện nút 'Thương Hội') -> dừng đi -> bấm Sạp Thương Hội (1056, 376).
        """
        self.log("\n=== [DI CHUYỂN ĐẾN THƯƠNG HỘI & MỞ SẠP] ===")
        self.force_foreground()

        # Bước 1: Đưa về Miền Hư Không
        self.go_to_mien_hu_khong()

        # Bước 2: Lần 1 (dịch chuyển tới gần teleport gần Thương Hội - chờ load map 10.0s)
        if not self._teleport_to_thuong_hoi_via_finni(pass_idx=1, wait_after=10.0):
            return False

        # Bước 3: Lần 2 (xoay thẳng camera về trực diện Thương Hội)
        if not self._teleport_to_thuong_hoi_via_finni(pass_idx=2, wait_after=2.5):
            return False

        # Bước 4: Bỏ Shift, chỉ giữ W đi thẳng tới Thương Hội, vừa đi vừa tap F đến khi thấy bảng Gulrad
        self.log("-> [Bước 4] Giữ [W] đi thẳng tới Thương Hội (không bấm Shift), vừa đi vừa tap [F] liên tục...")
        self.force_foreground()

        dialog_bbox = (880, 260, 1260, 480)
        opened_gulrad = False
        pydirectinput.keyDown("w")
        try:
            t_start = time.time()
            last_f = 0.0
            while time.time() - t_start < max_run_seconds:
                self.check_hotkeys()
                now = time.time()
                if now - last_f >= 0.25:
                    pydirectinput.keyDown("f")
                    time.sleep(0.05)
                    pydirectinput.keyUp("f")
                    last_f = time.time()

                found, cx, cy, score, sc = self.find_template_multiscale(
                    "sap_thuong_hoi_btn",
                    bbox=dialog_bbox,
                    threshold=0.70,
                    scale_min=0.75,
                    scale_max=1.20,
                    scale_step=0.05,
                )
                if found:
                    self.log(f"-> [OK] Đã hiện bảng tương tác Gulrad [Thương Hội] tại ({cx}, {cy}) (score {score:.2f}, {sc:.2f}x)!")
                    opened_gulrad = True
                    break
                time.sleep(0.05)
        finally:
            self.release_movement_keys()

        if not opened_gulrad:
            self.log(f"[!] Hết {max_run_seconds:.1f}s chạy tới Thương Hội mà chưa thấy bảng tương tác Gulrad.")
            return False

        self._sleep_hotkeys(0.4)
        self.log("-> Bấm chọn [Sạp Thương Hội] (1056, 376)...")
        self.click_coord("btn_sap_thuong_hoi", delay=1.8, move_wait=0.25)
        self.log("[OK] Đã di chuyển tới Thương Hội và mở Sạp Thương Hội thành công!")
        return True


# ==============================================================================
# GIAO DIỆN ĐIỀU KHIỂN TINH GỌN (TKINTER GUI V2)
# ==============================================================================
class AutoSeriaV2App:
    def get_version_info(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = [
            os.path.join(base_dir, "version.json"),
            os.path.join(os.path.dirname(base_dir), "version.json"),
        ]
        for v_path in candidates:
            if os.path.exists(v_path):
                try:
                    with open(v_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        return {
                            "version": data.get("version", "1.1.0"),
                            "changelog": data.get("changelog", ""),
                        }
                except Exception:
                    pass
        return {"version": "1.1.0", "changelog": ""}

    def get_app_version(self):
        return self.get_version_info().get("version", "1.1.0")

    def __init__(self, root):
        self.root = root
        self.app_version = self.get_app_version()
        self.root.title(f"AutoCOA v{self.app_version} - Tool Tự Động Crystal of Atlan")
        # Giao diện hình chữ nhật đứng gọn gàng, tự đặt lệch phải nếu màn hình đủ rộng để không che game (0,0 -> 1366x768)
        win_w, win_h = 620, 820
        try:
            scr_w = self.root.winfo_screenwidth()
            pos_x = 1376 if scr_w >= 1376 + win_w else max(0, scr_w - win_w - 10)
            self.root.geometry(f"{win_w}x{win_h}+{pos_x}+20")
        except Exception:
            self.root.geometry(f"{win_w}x{win_h}")
        self.root.minsize(580, 720)

        self.engine = SeriaEngineV2(log_callback=self.append_log)
        self.worker_thread = None

        self.init_variables()
        self.build_ui()
        self.load_config()
        self.sync_header_checks()
        self.sync_bk_header_checks()

    def init_variables(self):
        self.total_chars_var = tk.IntVar(value=7)
        self.start_slot_var = tk.IntVar(value=1)
        self.already_in_lobby_var = tk.BooleanVar(value=True)
        self.run_mode_var = tk.StringVar(value="🔁 Theo Giai Đoạn (Mới)")
        self.filter_bots_cp_nt_var = tk.BooleanVar(value=False)
        self.auto_skill_cp_nt_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Sẵn sàng")

        self.slot_vars = {}
        for s in range(1, 13):
            self.slot_vars[s] = {
                "enabled": tk.BooleanVar(value=(s <= 7)),
                "do_cp": tk.BooleanVar(value=True),
                "cp_times": tk.IntVar(value=1),
                "do_nt": tk.BooleanVar(value=True),
                "nt_times": tk.IntVar(value=2),
                "do_chk": tk.BooleanVar(value=True),
                "chk_times": tk.IntVar(value=1),
                "do_daily": tk.BooleanVar(value=True),
                "do_ve_sap": tk.BooleanVar(value=False),
                "do_ve_so": tk.BooleanVar(value=False),
                "do_open_keys": tk.BooleanVar(value=False),
            }

        self.daily_opts = {
            "phuc_loi": tk.BooleanVar(value=True),
            "pin": tk.BooleanVar(value=True),
            "ham_doi": tk.BooleanVar(value=True),
            "thu": tk.BooleanVar(value=True),
            "kho": tk.BooleanVar(value=True),
            "so_tay": tk.BooleanVar(value=True),
            "ve_sap": tk.BooleanVar(value=True),
            "ve_so": tk.BooleanVar(value=True),
            "open_keys": tk.BooleanVar(value=True),
            "gui_ban_vang": tk.BooleanVar(value=False),
            "mua_giay_phep": tk.BooleanVar(value=False),
            "cay_clone_vang": tk.BooleanVar(value=False),
            "cay_clone_vang_ld": tk.BooleanVar(value=False),
        }
        self.cay_clone_vang_times_var = tk.IntVar(value=1)
        self.gui_ban_vang_amount_var = tk.StringVar(value="50K Vàng")
        self.cay_clone_vang_ld_times_var = tk.IntVar(value=1)
        self.cay_clone_vang_ld_count_var = tk.IntVar(value=1)
        self.clone_invite_code_var = tk.StringVar(value="")
        self.clone_stage2_turns_var = tk.IntVar(value=5)
        self.clone_base_name_var = tk.StringVar(value="tzu")
        self.clone_name_idx_var = tk.IntVar(value=1)
        self.clone_cici_start_var = tk.IntVar(value=1)
        self.clone_cici_end_var = tk.IntVar(value=6)

        self.test_slot_var = tk.IntVar(value=2)

        # Biến Tích All cho từng cột
        self.all_enabled_var = tk.BooleanVar(value=False)
        self.all_cp_var = tk.BooleanVar(value=True)
        self.all_nt_var = tk.BooleanVar(value=True)
        self.all_chk_var = tk.BooleanVar(value=True)
        self.speed_mode_var = tk.StringVar(value="⚖ Chuẩn (1.0x)")
        self.all_daily_var = tk.BooleanVar(value=True)
        self.all_ve_sap_var = tk.BooleanVar(value=False)
        self.all_ve_so_var = tk.BooleanVar(value=False)
        self.all_open_keys_var = tk.BooleanVar(value=False)

        # Biến Hộp Tinh Thể & Chìa Khóa theo từng nhân vật (12 Slot)
        self.box_key_slots = {}
        for s in range(1, 13):
            self.box_key_slots[s] = {
                "enabled": tk.BooleanVar(value=(s <= 7)),
                "buy_box_type": tk.StringVar(value="Hộp 1"),
                "do_exchange": tk.BooleanVar(value=True),
                "use_l8": tk.IntVar(value=3),
                "use_t8": tk.IntVar(value=3),
                "use_s8": tk.IntVar(value=3),
                "use_h4": tk.IntVar(value=3),
                "use_k8": tk.IntVar(value=3),
                "use_d8": tk.IntVar(value=3),
                "use_q8": tk.IntVar(value=3),
                "use_v8": tk.IntVar(value=3),
            }

        self.all_bk_enabled_var = tk.BooleanVar(value=False)
        self.all_bk_exchange_var = tk.BooleanVar(value=True)

    def build_ui(self):
        self.style = ttk.Style()
        self.style.configure("Header.TCheckbutton", font=("Segoe UI", 8, "bold"))

        header = tk.Frame(self.root, bg="#1e293b", height=44)
        header.pack(fill="x", side="top")
        tk.Label(
            header,
            text=f"⚡ AUTOCOA (v{self.app_version})",
            font=("Segoe UI", 11, "bold"),
            fg="#38bdf8",
            bg="#1e293b",
        ).pack(side="left", padx=(12, 4), pady=8)

        btn_guide = tk.Button(
            header,
            text="ⓘ",
            font=("Segoe UI", 11, "bold"),
            fg="#e0f2fe",
            bg="#0284c7",
            activebackground="#0369a1",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=6,
            pady=0,
            cursor="hand2",
            command=self.show_user_guide,
        )
        btn_guide.pack(side="left", padx=4, pady=8)

        self.btn_changelog = tk.Button(
            header,
            text="🔔",
            font=("Segoe UI", 10, "bold"),
            fg="#fef3c7",
            bg="#d97706",
            activebackground="#b45309",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=6,
            pady=1,
            cursor="hand2",
            command=self.show_changelog,
        )
        self.btn_changelog.pack(side="left", padx=2, pady=8)

        status_lbl = tk.Label(
            header,
            textvariable=self.status_var,
            font=("Segoe UI", 9, "italic"),
            fg="#facc15",
            bg="#1e293b",
        )
        status_lbl.pack(side="right", padx=12, pady=8)

        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=6, pady=6)

        tab_main = ttk.Frame(nb)
        tab_daily = ttk.Frame(nb)
        tab_box = ttk.Frame(nb)
        tab_clone = ttk.Frame(nb)
        nb.add(tab_main, text="  ⚙ Cấu Hình & Chạy  ")
        nb.add(tab_daily, text="  🎁 Tùy Chọn Daily  ")
        nb.add(tab_box, text="  💎 Hộp Tinh Thể & Chìa  ")
        nb.add(tab_clone, text="  🌱 50 Clone  ")

        # TAB 1: CÀI ĐẶT CHUNG (2 DÒNG GỌN)
        top_bar = ttk.LabelFrame(tab_main, text=" Cài đặt chung & Phím tắt ")
        top_bar.pack(fill="x", padx=8, pady=4)

        top_r1 = ttk.Frame(top_bar)
        top_r1.pack(fill="x", padx=6, pady=(4, 2))
        ttk.Label(top_r1, text="Tổng NV:").pack(side="left", padx=(2, 2))
        ttk.Spinbox(top_r1, from_=1, to=12, textvariable=self.total_chars_var, width=4).pack(side="left", padx=2)
        ttk.Label(top_r1, text="Từ NV:").pack(side="left", padx=(8, 2))
        ttk.Spinbox(top_r1, from_=1, to=12, textvariable=self.start_slot_var, width=4).pack(side="left", padx=2)
        ttk.Button(top_r1, text="📌 Ghim Game", command=self.engine.lock_game_window).pack(side="left", padx=(6, 4))
        ttk.Label(top_r1, text="Tốc độ:").pack(side="left", padx=(4, 2))
        cbo_speed = ttk.Combobox(
            top_r1,
            values=["⚖ Chuẩn (1.0x)", "⚡ Nhanh (0.75x)", "🛡 Chậm (1.30x)"],
            textvariable=self.speed_mode_var,
            width=13,
            state="readonly"
        )
        cbo_speed.pack(side="left", padx=2)
        cbo_speed.bind("<<ComboboxSelected>>", lambda e: self.engine.set_speed_mode(self.speed_mode_var.get()))
        tk.Label(top_r1, text="[F5: Pause | F12: Dừng]", fg="#ef4444", font=("Segoe UI", 8, "bold")).pack(side="right", padx=2)

        top_r2 = ttk.Frame(top_bar)
        top_r2.pack(fill="x", padx=6, pady=(2, 4))
        ttk.Checkbutton(
            top_r2,
            text="Đang ở sẵn Sảnh con này",
            variable=self.already_in_lobby_var,
        ).pack(side="left", padx=2)
        ttk.Checkbutton(
            top_r2,
            text="Lọc 4 Bot (CP/Ngục)",
            variable=self.filter_bots_cp_nt_var,
            command=lambda: setattr(self.engine, "filter_bots_cp_nt", self.filter_bots_cp_nt_var.get()),
        ).pack(side="left", padx=(10, 2))
        ttk.Checkbutton(
            top_r2,
            text="⚔️ Tự đánh Boss (CP/Ngục)",
            variable=self.auto_skill_cp_nt_var,
            command=lambda: setattr(self.engine, "auto_skill_cp_nt", self.auto_skill_cp_nt_var.get()),
        ).pack(side="left", padx=(8, 2))

        # BẢNG 12 SLOT DẠNG LƯỚI CĂN THẲNG CỘT
        slots_frame = ttk.LabelFrame(tab_main, text=" Cấu hình từng nhân vật ")
        slots_frame.pack(fill="both", expand=True, padx=8, pady=4)

        hdr = ttk.Frame(slots_frame)
        hdr.pack(fill="x", padx=4, pady=(3, 1))
        col_specs = [
            (0, 50), (1, 55), (2, 45), (3, 38), (4, 52), (5, 38), (6, 48), (7, 38), (8, 85)
        ]
        for col_i, min_w in col_specs:
            hdr.columnconfigure(col_i, minsize=min_w)

        ttk.Checkbutton(hdr, text="Bật", variable=self.all_enabled_var, command=self.toggle_all_enabled, style="Header.TCheckbutton").grid(row=0, column=0, sticky="w", padx=3)
        ttk.Label(hdr, text="Slot", font=("Segoe UI", 8, "bold")).grid(row=0, column=1, sticky="w", padx=2)
        ttk.Checkbutton(hdr, text="CP", variable=self.all_cp_var, command=self.toggle_all_cp, style="Header.TCheckbutton").grid(row=0, column=2, sticky="w", padx=2)
        ttk.Label(hdr, text="SL", font=("Segoe UI", 8, "bold")).grid(row=0, column=3, sticky="w", padx=2)
        ttk.Checkbutton(hdr, text="Ngục", variable=self.all_nt_var, command=self.toggle_all_nt, style="Header.TCheckbutton").grid(row=0, column=4, sticky="w", padx=2)
        ttk.Label(hdr, text="SL", font=("Segoe UI", 8, "bold")).grid(row=0, column=5, sticky="w", padx=2)
        ttk.Checkbutton(hdr, text="Cõi", variable=self.all_chk_var, command=self.toggle_all_chk, style="Header.TCheckbutton").grid(row=0, column=6, sticky="w", padx=2)
        ttk.Label(hdr, text="SL", font=("Segoe UI", 8, "bold")).grid(row=0, column=7, sticky="w", padx=2)
        ttk.Checkbutton(hdr, text="Daily (Tất cả)", variable=self.all_daily_var, command=self.toggle_all_daily, style="Header.TCheckbutton").grid(row=0, column=8, sticky="w", padx=2)

        canvas = tk.Canvas(slots_frame, height=210, highlightthickness=0)
        scrollbar = ttk.Scrollbar(slots_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=4, pady=2)
        scrollbar.pack(side="right", fill="y", pady=2)

        for col_i, min_w in col_specs:
            scrollable_frame.columnconfigure(col_i, minsize=min_w)

        for s in range(1, 13):
            r_idx = s - 1
            vars_s = self.slot_vars[s]
            ttk.Checkbutton(scrollable_frame, variable=vars_s["enabled"], command=self.sync_header_checks).grid(row=r_idx, column=0, sticky="w", padx=3, pady=2)
            ttk.Label(scrollable_frame, text=f"Slot {s:2d}:").grid(row=r_idx, column=1, sticky="w", padx=2, pady=2)
            ttk.Checkbutton(scrollable_frame, text="CP", variable=vars_s["do_cp"], command=self.sync_header_checks).grid(row=r_idx, column=2, sticky="w", padx=2, pady=2)
            ttk.Spinbox(scrollable_frame, from_=0, to=10, textvariable=vars_s["cp_times"], width=3).grid(row=r_idx, column=3, sticky="w", padx=2, pady=2)
            ttk.Checkbutton(scrollable_frame, text="Ngục", variable=vars_s["do_nt"], command=self.sync_header_checks).grid(row=r_idx, column=4, sticky="w", padx=2, pady=2)
            ttk.Spinbox(scrollable_frame, from_=0, to=10, textvariable=vars_s["nt_times"], width=3).grid(row=r_idx, column=5, sticky="w", padx=2, pady=2)
            ttk.Checkbutton(scrollable_frame, text="Cõi", variable=vars_s["do_chk"], command=self.sync_header_checks).grid(row=r_idx, column=6, sticky="w", padx=2, pady=2)
            ttk.Spinbox(scrollable_frame, from_=0, to=10, textvariable=vars_s["chk_times"], width=3).grid(row=r_idx, column=7, sticky="w", padx=2, pady=2)
            ttk.Checkbutton(scrollable_frame, text="Daily", variable=vars_s["do_daily"], command=self.sync_header_checks).grid(row=r_idx, column=8, sticky="w", padx=2, pady=2)

        # KHU VỰC THỬ NGHIỆM
        test_frame = ttk.LabelFrame(tab_main, text=" Khu vực thử nghiệm ")
        test_frame.pack(fill="x", padx=8, pady=4)

        test_row1 = ttk.Frame(test_frame)
        test_row1.pack(fill="x", padx=5, pady=3)
        ttk.Label(test_row1, text="Slot test:", font=("Segoe UI", 8, "bold")).pack(side="left", padx=3)
        ttk.Spinbox(test_row1, from_=1, to=12, textvariable=self.test_slot_var, width=4).pack(side="left", padx=3)
        ttk.Button(test_row1, text="▶ Đổi NV (Thay Thế)", command=lambda: self.run_test_switch(is_direct=False)).pack(side="left", padx=4, fill="x", expand=True)
        ttk.Button(test_row1, text="💰 Cày Clone Vàng", command=self.run_test_cay_clone_vang).pack(side="left", padx=4, fill="x", expand=True)
        ttk.Button(test_row1, text="🌱 Test 50 Clone", command=self.run_test_50_clone).pack(side="left", padx=4, fill="x", expand=True)

        test_row2 = ttk.Frame(test_frame)
        test_row2.pack(fill="x", padx=5, pady=3)
        ttk.Button(test_row2, text="▶ Test 1 Khe Nứt", command=self.run_test_chk).pack(side="left", padx=2, fill="x", expand=True)
        ttk.Button(test_row2, text="▶ Test 1 Chinh Phạt", command=self.run_test_cp).pack(side="left", padx=2, fill="x", expand=True)
        ttk.Button(test_row2, text="▶ Test 1 Ngục Tối", command=self.run_test_nt).pack(side="left", padx=2, fill="x", expand=True)
        ttk.Button(test_row2, text="▶ Test Daily", command=self.run_test_daily).pack(side="left", padx=2, fill="x", expand=True)

        # THANH NÚT CHẠY CHÍNH
        ctrl_bar = ttk.Frame(tab_main)
        ctrl_bar.pack(fill="x", padx=8, pady=6)

        btn_start = tk.Button(
            ctrl_bar,
            text="🚀 BẮT ĐẦU",
            font=("Segoe UI", 10, "bold"),
            bg="#16a34a",
            fg="white",
            padx=12,
            pady=6,
            command=self.start_full_auto,
        )
        btn_start.pack(side="left", padx=3, fill="x", expand=True)

        btn_run_current = tk.Button(
            ctrl_bar,
            text="⚡ CHẠY NV HIỆN TẠI",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="white",
            padx=10,
            pady=6,
            command=self.start_current_character_only,
        )
        btn_run_current.pack(side="left", padx=3, fill="x", expand=True)

        btn_stop = tk.Button(
            ctrl_bar,
            text="⏹ DỪNG (F12)",
            font=("Segoe UI", 10, "bold"),
            bg="#dc2626",
            fg="white",
            padx=10,
            pady=6,
            command=self.stop_auto,
        )
        btn_stop.pack(side="right", padx=3, fill="x", expand=True)

        # TAB 2: TÙY CHỌN DAILY (ĐÃ TÍCH HỢP VÉ SẠP, VÉ SỐ & MỞ CHÌA)
        daily_card = ttk.LabelFrame(tab_daily, text=" Các mục Daily cần thực hiện (Đã tích hợp Vé Sạp, Vé Số & Mở Chìa) ")
        daily_card.pack(fill="both", expand=True, padx=10, pady=10)

        ttk.Checkbutton(daily_card, text="1. Nhận Phúc Lợi Ngày (Cửa Hàng -> Gói Tuần -> Phúc Lợi)", variable=self.daily_opts["phuc_loi"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="2. Dùng Pin Thể Lực (Icon Pin -> Dùng)", variable=self.daily_opts["pin"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="3. Điểm danh Hạm Đội (Menu -> Hạm Đội -> Điểm Danh)", variable=self.daily_opts["ham_doi"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="4. Nhận Hòm Thư Toàn Bộ (Menu -> Hòm Thư)", variable=self.daily_opts["thu"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="5. Kho (Nạp Vàng & Gộp Đồ -> Phím B thoát)", variable=self.daily_opts["kho"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="6. Nhận Quà Sổ Tay (Mốc 20, 60, 80 -> Tắt sổ)", variable=self.daily_opts["so_tay"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="7. Dùng Vé Sạp Bất Ngờ (Túi Đồ -> Chọn bài -> Chia sẻ)", variable=self.daily_opts["ve_sap"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="8. Dùng Vé Số (Vé Mật Thất Lạc 5 vé)", variable=self.daily_opts["ve_so"]).pack(anchor="w", padx=14, pady=6)
        ttk.Checkbutton(daily_card, text="9. Mở Hộp Đổi 8 Chìa Khóa Raid (Túi Đồ -> Mở nhiều -> Đổi chìa)", variable=self.daily_opts["open_keys"]).pack(anchor="w", padx=14, pady=6)
        row_gui_ban_vang = ttk.Frame(daily_card)
        row_gui_ban_vang.pack(anchor="w", fill="x", padx=14, pady=6)
        ttk.Checkbutton(row_gui_ban_vang, text="10. Gửi Bán Vàng (Rút Vàng Thường Kho -> Menu -> Gửi Bán x8)", variable=self.daily_opts["gui_ban_vang"]).pack(side="left")
        ttk.Label(row_gui_ban_vang, text="   Số lượng:").pack(side="left")
        ttk.Combobox(
            row_gui_ban_vang,
            textvariable=self.gui_ban_vang_amount_var,
            values=["50K Vàng", "100K Vàng", "500K Vàng", "1M Vàng", "5 Triệu Vàng", "10M Vàng"],
            width=13,
            state="readonly",
        ).pack(side="left", padx=4)
        ttk.Checkbutton(daily_card, text="11. Mua Giấy Phép (Săn Bắt x35 & Truy Lùng x28 - Cửa Hàng Hạm Đội)", variable=self.daily_opts["mua_giay_phep"]).pack(anchor="w", padx=14, pady=6)

        row_gold = ttk.Frame(daily_card)
        row_gold.pack(fill="x", padx=14, pady=6)
        ttk.Checkbutton(row_gold, text="12. Cày Clone Vàng (Thánh Đường Băng -> Đại Tế Ác Hóa)", variable=self.daily_opts["cay_clone_vang"]).pack(side="left")
        ttk.Label(row_gold, text="   Số lần chạy:", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(10, 4))
        ttk.Spinbox(row_gold, from_=1, to=20, textvariable=self.cay_clone_vang_times_var, width=4).pack(side="left")

        row_gold_ld = ttk.Frame(daily_card)
        row_gold_ld.pack(fill="x", padx=14, pady=6)
        ttk.Checkbutton(row_gold_ld, text="13. Cày Clone Vàng + LDPlayer (Đại Tế Ác Hóa)", variable=self.daily_opts["cay_clone_vang_ld"]).pack(side="left")
        ttk.Label(row_gold_ld, text="   Số lần chạy:", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(10, 4))
        ttk.Spinbox(row_gold_ld, from_=1, to=50, textvariable=self.cay_clone_vang_ld_times_var, width=4).pack(side="left")
        ttk.Label(row_gold_ld, text="   Số tab LD:", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(10, 4))
        ttk.Spinbox(row_gold_ld, from_=1, to=3, textvariable=self.cay_clone_vang_ld_count_var, width=3).pack(side="left")

        tk.Label(
            daily_card,
            text="[Ghi chú]: Khi bật cột 'Daily' ở Tab 1, tool sẽ tự động chạy toàn bộ các mục được tích ở trên.",
            fg="#16a34a",
            font=("Segoe UI", 9, "italic"),
        ).pack(anchor="w", padx=14, pady=10)

        # TAB 3: HỘP TINH THỂ & CHÌA KHÓA RAID (CẤU HÌNH TỪNG NHÂN VẬT 1..12)
        top_box_frame = ttk.LabelFrame(tab_box, text=" Điều khiển tác vụ Hộp & Chìa ")
        top_box_frame.pack(fill="x", padx=8, pady=4)

        top_bk_r1 = ttk.Frame(top_box_frame)
        top_bk_r1.pack(fill="x", padx=6, pady=(4, 2))

        btn_run_bk_all = tk.Button(
            top_bk_r1,
            text="▶ CHẠY 12 NV (HỘP & CHÌA)",
            font=("Segoe UI", 9, "bold"),
            bg="#16a34a",
            fg="white",
            padx=8,
            pady=4,
            command=self.run_box_key_all,
        )
        btn_run_bk_all.pack(side="left", padx=3, fill="x", expand=True)

        btn_run_bk_curr = tk.Button(
            top_bk_r1,
            text="⚡ CHẠY NV HIỆN TẠI",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="white",
            padx=8,
            pady=4,
            command=self.run_box_key_current_slot,
        )
        btn_run_bk_curr.pack(side="left", padx=3, fill="x", expand=True)

        top_bk_r2 = ttk.Frame(top_box_frame)
        top_bk_r2.pack(fill="x", padx=6, pady=(3, 4))
        ttk.Label(top_bk_r2, text="Slot test:", font=("Segoe UI", 8, "bold")).pack(side="left", padx=(2, 2))
        ttk.Spinbox(top_bk_r2, from_=1, to=12, textvariable=self.test_slot_var, width=3).pack(side="left", padx=2)

        ttk.Label(top_bk_r2, text="Mua Hộp (All):", font=("Segoe UI", 8)).pack(side="left", padx=(6, 2))
        cbo_all_box = ttk.Combobox(top_bk_r2, values=["Hộp 1", "Hộp 2", "Cả 2", "Tắt"], width=6, state="readonly")
        cbo_all_box.set("Hộp 1")
        cbo_all_box.bind("<<ComboboxSelected>>", lambda e: self.apply_all_bk_buy_type(cbo_all_box.get()))
        cbo_all_box.pack(side="left", padx=2)

        ttk.Button(top_bk_r2, text="🛒 Test Mua", command=self.run_test_mua_hop).pack(side="left", padx=3, fill="x", expand=True)
        ttk.Button(top_bk_r2, text="🗝 Test Đổi", command=self.run_test_mo_hop_doi_chia).pack(side="left", padx=3, fill="x", expand=True)
        ttk.Button(top_bk_r2, text="🔓 Test Mở", command=self.run_test_use_keys).pack(side="left", padx=3, fill="x", expand=True)

        # BẢNG 12 SLOT HỘP & CHÌA (DẠNG LƯỚI GIỐNG TAB 1)
        bk_slots_frame = ttk.LabelFrame(tab_box, text=" Cấu hình Hộp & Chìa từng nhân vật ")
        bk_slots_frame.pack(fill="both", expand=True, padx=8, pady=4)

        hdr_bk = ttk.Frame(bk_slots_frame)
        hdr_bk.pack(fill="x", padx=4, pady=(3, 1))

        col_specs_bk = [
            (0, 40), (1, 46), (2, 66), (3, 38),
            (4, 36), (5, 36), (6, 36), (7, 36),
            (8, 36), (9, 36), (10, 36), (11, 36)
        ]
        for col_i, min_w in col_specs_bk:
            hdr_bk.columnconfigure(col_i, minsize=min_w)

        ttk.Checkbutton(hdr_bk, text="Bật", variable=self.all_bk_enabled_var, command=self.toggle_all_bk_enabled, style="Header.TCheckbutton").grid(row=0, column=0, sticky="w", padx=2)
        ttk.Label(hdr_bk, text="Slot", font=("Segoe UI", 8, "bold")).grid(row=0, column=1, sticky="w", padx=2)
        ttk.Label(hdr_bk, text="Mua Hộp", font=("Segoe UI", 8, "bold")).grid(row=0, column=2, sticky="w", padx=2)
        ttk.Checkbutton(hdr_bk, text="Đổi", variable=self.all_bk_exchange_var, command=self.toggle_all_bk_exchange, style="Header.TCheckbutton").grid(row=0, column=3, sticky="w", padx=2)

        key_labels = ["L8", "T8", "S8", "H4", "K8", "D8", "Q8", "V8"]
        for idx, k_txt in enumerate(key_labels):
            ttk.Label(hdr_bk, text=k_txt, font=("Segoe UI", 8, "bold")).grid(row=0, column=4 + idx, sticky="w", padx=2)

        canvas_bk = tk.Canvas(bk_slots_frame, height=220, highlightthickness=0)
        scrollbar_bk = ttk.Scrollbar(bk_slots_frame, orient="vertical", command=canvas_bk.yview)
        scrollable_frame_bk = ttk.Frame(canvas_bk)

        scrollable_frame_bk.bind("<Configure>", lambda e: canvas_bk.configure(scrollregion=canvas_bk.bbox("all")))
        canvas_bk.create_window((0, 0), window=scrollable_frame_bk, anchor="nw")
        canvas_bk.configure(yscrollcommand=scrollbar_bk.set)

        canvas_bk.pack(side="left", fill="both", expand=True, padx=4, pady=2)
        scrollbar_bk.pack(side="right", fill="y", pady=2)

        for col_i, min_w in col_specs_bk:
            scrollable_frame_bk.columnconfigure(col_i, minsize=min_w)

        for s in range(1, 13):
            r_idx = s - 1
            vars_bk = self.box_key_slots[s]
            ttk.Checkbutton(scrollable_frame_bk, variable=vars_bk["enabled"], command=self.sync_bk_header_checks).grid(row=r_idx, column=0, sticky="w", padx=2, pady=2)
            ttk.Label(scrollable_frame_bk, text=f"Slot {s:2d}:").grid(row=r_idx, column=1, sticky="w", padx=2, pady=2)
            
            cbo_box = ttk.Combobox(
                scrollable_frame_bk,
                values=["Hộp 1", "Hộp 2", "Cả 2", "Tắt"],
                textvariable=vars_bk["buy_box_type"],
                width=6,
                state="readonly"
            )
            cbo_box.grid(row=r_idx, column=2, sticky="w", padx=2, pady=2)

            ttk.Checkbutton(scrollable_frame_bk, variable=vars_bk["do_exchange"], command=self.sync_bk_header_checks).grid(row=r_idx, column=3, sticky="w", padx=2, pady=2)

            for idx, k_id in enumerate(["l8", "t8", "s8", "h4", "k8", "d8", "q8", "v8"]):
                ttk.Spinbox(scrollable_frame_bk, from_=0, to=99, textvariable=vars_bk[f"use_{k_id}"], width=3).grid(row=r_idx, column=4 + idx, sticky="w", padx=2, pady=2)

        note_bk = tk.Label(
            tab_box,
            text="• Mua Hộp: Chọn Hộp 1 hoặc Hộp 2 (mặc định 12 lần [+], có thể chọn Cả 2 hoặc Tắt).\n"
                 "• Đổi: Mở Hộp Tinh Thể trong Túi Đồ, bấm [MỞ NHIỀU] đổi các chìa có SL > 0.\n"
                 "• L8, T8, S8, H4, K8, D8, Q8, V8: Số lần mở mỗi chìa (0 = bỏ qua, mặc định 3 lần/chìa).",
            fg="#0369a1",
            font=("Segoe UI", 8),
            justify="left",
        )
        note_bk.pack(anchor="w", padx=12, pady=(2, 6))

        # TAB 4: 50 CLONE (CÀY CICI 1..6 LÊN CẤP 10 & NHẬP MÃ MỜI)
        clone_cfg = ttk.LabelFrame(tab_clone, text=" Cấu hình Cày 50 Clone (Sự kiện Bạn Bè Đồng Hành) ")
        clone_cfg.pack(fill="x", padx=10, pady=8)

        cl_r1 = ttk.Frame(clone_cfg)
        cl_r1.pack(fill="x", padx=8, pady=5)
        ttk.Label(cl_r1, text="Mã mời của bạn:").pack(side="left", padx=(0, 6))
        ttk.Entry(cl_r1, textvariable=self.clone_invite_code_var, width=22).pack(side="left", padx=(0, 14))
        ttk.Label(cl_r1, text="Số lần đi ải thứ 2:").pack(side="left", padx=(0, 6))
        ttk.Spinbox(cl_r1, from_=1, to=20, textvariable=self.clone_stage2_turns_var, width=5).pack(side="left")

        cl_r2 = ttk.Frame(clone_cfg)
        cl_r2.pack(fill="x", padx=8, pady=5)
        ttk.Label(cl_r2, text="Tên nhân vật:").pack(side="left", padx=(0, 6))
        ttk.Entry(cl_r2, textvariable=self.clone_base_name_var, width=14).pack(side="left", padx=(0, 10))
        ttk.Label(cl_r2, text="Số bắt đầu:").pack(side="left", padx=(0, 4))
        ttk.Spinbox(cl_r2, from_=1, to=999, textvariable=self.clone_name_idx_var, width=5).pack(side="left", padx=(0, 12))
        ttk.Label(cl_r2, text="Ví dụ: tzu + 1 -> tzu1, tzu2...", foreground="#64748b").pack(side="left")

        cl_r3 = ttk.Frame(clone_cfg)
        cl_r3.pack(fill="x", padx=8, pady=5)
        ttk.Label(cl_r3, text="Chạy từ Cici:").pack(side="left", padx=(0, 6))
        ttk.Spinbox(cl_r3, from_=1, to=6, textvariable=self.clone_cici_start_var, width=4).pack(side="left", padx=(0, 8))
        ttk.Label(cl_r3, text="đến Cici:").pack(side="left", padx=(0, 6))
        ttk.Spinbox(cl_r3, from_=1, to=6, textvariable=self.clone_cici_end_var, width=4).pack(side="left")

        clone_act = ttk.LabelFrame(tab_clone, text=" Điều khiển chạy 50 Clone ")
        clone_act.pack(fill="x", padx=10, pady=6)

        cl_b1 = ttk.Frame(clone_act)
        cl_b1.pack(fill="x", padx=8, pady=6)
        tk.Button(
            cl_b1,
            text="🚀 CHẠY 50 CLONE (Cici 1 → 6)",
            font=("Segoe UI", 9, "bold"),
            bg="#16a34a",
            fg="white",
            padx=10,
            pady=5,
            command=self.start_50_clone_full,
        ).pack(side="left", padx=4, fill="x", expand=True)
        tk.Button(
            cl_b1,
            text="▶ Tiếp tục từ Đặt Tên → Xong",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="white",
            padx=10,
            pady=5,
            command=self.start_50_clone_from_naming,
        ).pack(side="left", padx=4, fill="x", expand=True)

        tk.Label(
            tab_clone,
            text="• Chọn từ Cici 1 → 6: tự chọn server Việt Nam → skip intro → Thầy Rối Quỷ → Đặt tên (<tên><số>) →\n"
                 "  Mặc Áo Khởi Đầu → Ngoại Ô & spam ải 2 lên cấp 10 → Nhập Mã Mời → Đổi tài khoản sang Cici kế tiếp.\n"
                 "• Số thứ tự tên nhân vật sẽ tự động tăng sau mỗi clone hoàn thành (F5: Pause | F12: Dừng).",
            justify="left",
            fg="#475569",
            font=("Segoe UI", 8, "italic"),
        ).pack(anchor="w", padx=12, pady=6)

        # LOG FRAME
        log_frame = ttk.LabelFrame(self.root, text=" Nhật Ký Hoạt Động ")
        log_frame.pack(fill="both", expand=True, padx=6, pady=4)

        self.log_txt = scrolledtext.ScrolledText(log_frame, height=10, bg="#0f172a", fg="#f8fafc", font=("Consolas", 8))
        self.log_txt.pack(fill="both", expand=True, padx=4, pady=4)

    def show_user_guide(self):
        """Hiển thị cửa sổ Hướng Dẫn Sử Dụng chi tiết cho người mới."""
        if getattr(self, "_guide_win", None) is not None and self._guide_win.winfo_exists():
            self._guide_win.lift()
            self._guide_win.focus_force()
            return

        win = tk.Toplevel(self.root)
        self._guide_win = win
        win.title(f"Hướng Dẫn Nhanh - AutoCOA v{self.app_version}")
        win.geometry("540x500")
        win.minsize(460, 400)
        win.configure(bg="#0f172a")

        hdr = tk.Frame(win, bg="#1e293b", height=42)
        hdr.pack(fill="x", side="top")
        tk.Label(
            hdr,
            text="ⓘ  HƯỚNG DẪN SỬ DỤNG NHANH",
            font=("Segoe UI", 10, "bold"),
            fg="#38bdf8",
            bg="#1e293b",
        ).pack(side="left", padx=12, pady=10)

        guide_text = scrolledtext.ScrolledText(
            win,
            wrap="word",
            bg="#0f172a",
            fg="#e2e8f0",
            font=("Segoe UI", 9),
            padx=14,
            pady=10,
            relief="flat",
            borderwidth=0,
        )
        guide_text.pack(fill="both", expand=True, padx=6, pady=(6, 4))

        content = (
            "1. CHUẨN BỊ TRƯỚC KHI CHẠY\n"
            "• Mở game chế độ Cửa Sổ 1366x768, giao diện Mobile.\n"
            "• Đưa nhân vật ra Sảnh Chính, đóng hết bảng sự kiện.\n"
            "• Bấm [📌 Ghim Game] trên tool (không thu nhỏ cửa sổ game).\n\n"
            "2. CÀI ĐẶT NHANH\n"
            "• Tổng NV: Nhập đúng số nhân vật của acc (VD: 7 hoặc 12).\n"
            "• Từ NV: Slot muốn bắt đầu (bình thường để 1).\n"
            "• Đang ở sẵn Sảnh: Tick nếu con bắt đầu đã đứng sẵn ở Sảnh.\n"
            "• Lọc 4 Bot (CP/Ngục): Tắt = vào trận ngay cho nhanh; Bật = chỉ đi với 4 Bot. (Cõi luôn lọc 4 Bot).\n"
            "• Bảng 12 Slot: Tick [Bật] và các mục muốn đi (CP, Ngục, Cõi, Daily). Tool làm xong hết từng NV rồi tự đổi sang NV tiếp theo.\n"
            "• Tab Daily & Hộp/Chìa: Tick những mục cần làm (nếu tick Mua Giấy Phép, tool tự mua trước khi đi CP/Ngục).\n\n"
            "3. CHẠY & PHÍM TẮT\n"
            "• [🚀 BẮT ĐẦU]: Chạy toàn bộ nhân vật đã bật.\n"
            "• [⚡ CHẠY NV HIỆN TẠI]: Chỉ chạy con đang đứng ở Sảnh.\n"
            "• [F5]: Tạm dừng / Tiếp tục  |  [F12]: Dừng ngay lập tức.\n"
            "• Không chạm chuột/phím khi tool đang chạy.\n\n"
            "4. CHẠY TIẾP KHI LỖI GIỮA CHỪNG\n"
            "• Bấm F12 dừng → chỉnh [Từ NV] đúng con đang dở → bấm [🚀 BẮT ĐẦU].\n"
        )
        guide_text.insert("1.0", content)
        guide_text.configure(state="disabled")

        btn_close = tk.Button(
            win,
            text="Đóng hướng dẫn",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="white",
            padx=16,
            pady=5,
            relief="flat",
            cursor="hand2",
            command=win.destroy,
        )
        btn_close.pack(pady=(2, 10))

    def show_changelog(self):
        """Hiển thị cửa sổ Nhật Ký Cập Nhật (Có Gì Mới) theo phiên bản."""
        if getattr(self, "_changelog_win", None) is not None and self._changelog_win.winfo_exists():
            self._changelog_win.lift()
            self._changelog_win.focus_force()
            return

        win = tk.Toplevel(self.root)
        self._changelog_win = win
        win.title(f"Có Gì Mới - AutoCOA v{self.app_version}")
        win.geometry("520x420")
        win.minsize(440, 340)
        win.configure(bg="#0f172a")

        hdr = tk.Frame(win, bg="#1e293b", height=42)
        hdr.pack(fill="x", side="top")
        tk.Label(
            hdr,
            text=f"🔔  CẬP NHẬT MỚI — AUTOCOA v{self.app_version}",
            font=("Segoe UI", 10, "bold"),
            fg="#fbbf24",
            bg="#1e293b",
        ).pack(side="left", padx=12, pady=10)

        log_box = scrolledtext.ScrolledText(
            win,
            wrap="word",
            bg="#0f172a",
            fg="#e2e8f0",
            font=("Segoe UI", 9),
            padx=14,
            pady=10,
            relief="flat",
            borderwidth=0,
        )
        log_box.pack(fill="both", expand=True, padx=6, pady=(6, 4))

        history = (
            "★ Bản v1.3.9 (Mới nhất)\n"
            "• Thêm tab [50 Clone]: tự động chạy 6 Cici, đặt tên kèm số thứ tự, đi ải & nhập mã mời.\n"
            "• Mục [10. Gửi Bán Vàng]: thêm chọn số lượng vàng gửi bán (50K -> 10M Vàng).\n"
            "• Ải [Chinh Phạt]: cập nhật lộ trình W 2.0s -> nhấp D nhẹ 0.22s -> W 4.0s vào vòng sáng lệch phải.\n\n"
            "★ Bản v1.3.8\n"
            "• Cày Clone Vàng + LDPlayer: Chạy 30.0s đầu -> vừa chạy [W + Shift + V] vừa xả combo 1..5,E mỗi 5.0s; khiêu chiến lại qua Cột Thủy Tinh.\n"
            "• Bấm bằng nhận diện hình ảnh cho tab [Thánh Đường Băng] & thẻ [Đại Tế Ác Hóa].\n\n"
            "★ Bản v1.3.7\n"
            "• Cày Clone Vàng (mục 12 & 13): Tăng thời gian chạy 1 mạch tới Boss lên 40.0s (W + Shift + Space + V).\n"
        )

        log_box.insert("1.0", history)
        log_box.configure(state="disabled")

        btn_close = tk.Button(
            win,
            text="Đóng",
            font=("Segoe UI", 9, "bold"),
            bg="#d97706",
            fg="white",
            padx=18,
            pady=5,
            relief="flat",
            cursor="hand2",
            command=win.destroy,
        )
        btn_close.pack(pady=(2, 10))

    def append_log(self, text):
        try:
            if hasattr(self, "engine"):
                self.engine.blackbox_write_log(text)
        except Exception:
            pass

        def _append():
            self.log_txt.insert(tk.END, text + "\n")
            self.log_txt.see(tk.END)
        self.root.after(0, _append)

    @staticmethod
    def _safe_int(var, default=0):
        try:
            return int(var.get())
        except Exception:
            return default

    def save_config(self):
        data = {
            "total_chars": self._safe_int(self.total_chars_var, 7),
            "start_slot": self._safe_int(self.start_slot_var, 1),
            "already_in_lobby": self.already_in_lobby_var.get(),
            "run_mode": self.run_mode_var.get(),
            "filter_bots_cp_nt": self.filter_bots_cp_nt_var.get(),
            "auto_skill_cp_nt": self.auto_skill_cp_nt_var.get(),
            "speed_mode": self.speed_mode_var.get(),
            "cam_px_per_deg": getattr(self.engine, "cam_px_per_deg", 2.1),
            "cam_sign": getattr(self.engine, "cam_sign", 1),
            "cam_use_rel": getattr(self.engine, "cam_use_rel", False),
            "cay_clone_vang_times": self._safe_int(self.cay_clone_vang_times_var, 1),
            "gui_ban_vang_amount": self.gui_ban_vang_amount_var.get(),
            "cay_clone_vang_ld_times": self._safe_int(self.cay_clone_vang_ld_times_var, 1),
            "cay_clone_vang_ld_count": self._safe_int(self.cay_clone_vang_ld_count_var, 1),
            "clone_invite_code": self.clone_invite_code_var.get().strip(),
            "clone_stage2_turns": self._safe_int(self.clone_stage2_turns_var, 5),
            "clone_base_name": self.clone_base_name_var.get().strip() or "tzu",
            "clone_name_idx": self._safe_int(self.clone_name_idx_var, 1),
            "clone_cici_start": self._safe_int(self.clone_cici_start_var, 1),
            "clone_cici_end": self._safe_int(self.clone_cici_end_var, 6),
            "slots": {},
            "box_key_slots": {},
            "daily_opts": {k: v.get() for k, v in self.daily_opts.items()},
        }
        for s in range(1, 13):
            data["slots"][str(s)] = {
                "enabled": self.slot_vars[s]["enabled"].get(),
                "do_cp": self.slot_vars[s]["do_cp"].get(),
                "cp_times": self._safe_int(self.slot_vars[s]["cp_times"], 1),
                "do_nt": self.slot_vars[s]["do_nt"].get(),
                "nt_times": self._safe_int(self.slot_vars[s]["nt_times"], 2),
                "do_chk": self.slot_vars[s]["do_chk"].get(),
                "chk_times": self._safe_int(self.slot_vars[s]["chk_times"], 1),
                "do_daily": self.slot_vars[s]["do_daily"].get(),
                "do_ve_sap": self.slot_vars[s]["do_ve_sap"].get(),
                "do_ve_so": self.slot_vars[s]["do_ve_so"].get(),
                "do_open_keys": self.slot_vars[s]["do_open_keys"].get(),
            }
            bk = self.box_key_slots[s]
            data["box_key_slots"][str(s)] = {
                "enabled": bk["enabled"].get(),
                "buy_box_type": bk["buy_box_type"].get(),
                "do_exchange": bk["do_exchange"].get(),
                "use_l8": self._safe_int(bk["use_l8"], 3),
                "use_t8": self._safe_int(bk["use_t8"], 3),
                "use_s8": self._safe_int(bk["use_s8"], 3),
                "use_h4": self._safe_int(bk["use_h4"], 3),
                "use_k8": self._safe_int(bk["use_k8"], 3),
                "use_d8": self._safe_int(bk["use_d8"], 3),
                "use_q8": self._safe_int(bk["use_q8"], 3),
                "use_v8": self._safe_int(bk["use_v8"], 3),
            }
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.append_log(f"[!] Lỗi lưu file cấu hình: {e}")

    def load_config(self):
        if not os.path.exists(CONFIG_FILE):
            return
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.total_chars_var.set(data.get("total_chars", 7))
            self.start_slot_var.set(data.get("start_slot", 1))
            self.already_in_lobby_var.set(data.get("already_in_lobby", True))
            self.run_mode_var.set(data.get("run_mode", "🔁 Theo Giai Đoạn (Mới)"))
            saved_filter = bool(data.get("filter_bots_cp_nt", False))
            self.filter_bots_cp_nt_var.set(saved_filter)
            self.engine.filter_bots_cp_nt = saved_filter
            saved_skill = bool(data.get("auto_skill_cp_nt", False))
            self.auto_skill_cp_nt_var.set(saved_skill)
            self.engine.auto_skill_cp_nt = saved_skill
            saved_speed = data.get("speed_mode", "⚖ Chuẩn (1.0x)")
            self.speed_mode_var.set(saved_speed)
            self.engine.set_speed_mode(saved_speed)
            self.engine.cam_px_per_deg = float(data.get("cam_px_per_deg", 2.1))
            self.engine.cam_sign = int(data.get("cam_sign", 1))
            self.engine.cam_use_rel = bool(data.get("cam_use_rel", False))
            self.cay_clone_vang_times_var.set(data.get("cay_clone_vang_times", 1))
            self.gui_ban_vang_amount_var.set(data.get("gui_ban_vang_amount", "50K Vàng"))
            self.cay_clone_vang_ld_times_var.set(data.get("cay_clone_vang_ld_times", 1))
            self.cay_clone_vang_ld_count_var.set(data.get("cay_clone_vang_ld_count", 1))
            self.clone_invite_code_var.set(data.get("clone_invite_code", ""))
            self.clone_stage2_turns_var.set(data.get("clone_stage2_turns", 5))
            self.clone_base_name_var.set(data.get("clone_base_name", "tzu"))
            self.clone_name_idx_var.set(data.get("clone_name_idx", 1))
            self.clone_cici_start_var.set(data.get("clone_cici_start", 1))
            self.clone_cici_end_var.set(data.get("clone_cici_end", 6))
            slots = data.get("slots", {})
            for s_str, cfg in slots.items():
                try:
                    s = int(s_str)
                    if s in self.slot_vars:
                        self.slot_vars[s]["enabled"].set(cfg.get("enabled", s <= 7))
                        self.slot_vars[s]["do_cp"].set(cfg.get("do_cp", True))
                        self.slot_vars[s]["cp_times"].set(cfg.get("cp_times", 1))
                        self.slot_vars[s]["do_nt"].set(cfg.get("do_nt", True))
                        self.slot_vars[s]["nt_times"].set(cfg.get("nt_times", 2))
                        self.slot_vars[s]["do_chk"].set(cfg.get("do_chk", True))
                        self.slot_vars[s]["chk_times"].set(cfg.get("chk_times", 1))
                        self.slot_vars[s]["do_daily"].set(cfg.get("do_daily", True))
                        self.slot_vars[s]["do_ve_sap"].set(cfg.get("do_ve_sap", False))
                        self.slot_vars[s]["do_ve_so"].set(cfg.get("do_ve_so", False))
                        self.slot_vars[s]["do_open_keys"].set(cfg.get("do_open_keys", False))
                except Exception:
                    pass

            bk_slots = data.get("box_key_slots", {})
            for s_str, b_cfg in bk_slots.items():
                try:
                    s = int(s_str)
                    if s in self.box_key_slots:
                        target = self.box_key_slots[s]
                        target["enabled"].set(b_cfg.get("enabled", s <= 7))
                        if "buy_box_type" in b_cfg:
                            target["buy_box_type"].set(b_cfg["buy_box_type"])
                        elif b_cfg.get("do_buy_box", True) is False:
                            target["buy_box_type"].set("Tắt")
                        else:
                            target["buy_box_type"].set("Hộp 1")
                        target["do_exchange"].set(b_cfg.get("do_exchange", True))
                        for k in ["l8", "t8", "s8", "h4", "k8", "d8", "q8", "v8"]:
                            target[f"use_{k}"].set(b_cfg.get(f"use_{k}", 3))
                except Exception:
                    pass

            daily = data.get("daily_opts", {})
            for k, val in daily.items():
                if k in self.daily_opts:
                    self.daily_opts[k].set(val)
        except Exception as e:
            self.append_log(f"[!] Không đọc được file cấu hình cũ: {e}")
        self.sync_header_checks()
        self.sync_bk_header_checks()

    def sync_header_checks(self):
        """Đồng bộ trạng thái của các ô Tích All ở tiêu đề bảng theo trạng thái của 12 slot."""
        self.all_enabled_var.set(all(self.slot_vars[s]["enabled"].get() for s in range(1, 13)))
        self.all_cp_var.set(all(self.slot_vars[s]["do_cp"].get() for s in range(1, 13)))
        self.all_nt_var.set(all(self.slot_vars[s]["do_nt"].get() for s in range(1, 13)))
        self.all_chk_var.set(all(self.slot_vars[s]["do_chk"].get() for s in range(1, 13)))
        self.all_daily_var.set(all(self.slot_vars[s]["do_daily"].get() for s in range(1, 13)))

    def toggle_all_enabled(self):
        val = self.all_enabled_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["enabled"].set(val)

    def toggle_all_cp(self):
        val = self.all_cp_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["do_cp"].set(val)

    def toggle_all_nt(self):
        val = self.all_nt_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["do_nt"].set(val)

    def toggle_all_chk(self):
        val = self.all_chk_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["do_chk"].set(val)

    def toggle_all_daily(self):
        val = self.all_daily_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["do_daily"].set(val)

    def toggle_all_ve_sap(self):
        val = self.all_ve_sap_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["do_ve_sap"].set(val)

    def toggle_all_ve_so(self):
        val = self.all_ve_so_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["do_ve_so"].set(val)

    def toggle_all_open_keys(self):
        val = self.all_open_keys_var.get()
        for s in range(1, 13):
            self.slot_vars[s]["do_open_keys"].set(val)

    def sync_bk_header_checks(self):
        """Đồng bộ trạng thái ô Tích All ở tiêu đề bảng Hộp & Chìa."""
        self.all_bk_enabled_var.set(all(self.box_key_slots[s]["enabled"].get() for s in range(1, 13)))
        self.all_bk_exchange_var.set(all(self.box_key_slots[s]["do_exchange"].get() for s in range(1, 13)))

    def toggle_all_bk_enabled(self):
        val = self.all_bk_enabled_var.get()
        for s in range(1, 13):
            self.box_key_slots[s]["enabled"].set(val)

    def toggle_all_bk_exchange(self):
        val = self.all_bk_exchange_var.get()
        for s in range(1, 13):
            self.box_key_slots[s]["do_exchange"].set(val)

    def apply_all_bk_buy_type(self, val):
        for s in range(1, 13):
            self.box_key_slots[s]["buy_box_type"].set(val)

    def _execute_character_box_key(self, slot_num, slot_label):
        """Thực thi chuỗi Hộp & Chìa riêng cho 1 nhân vật (Mua Hộp -> Đổi Chìa -> Mở Chìa)."""
        if not self.engine.is_running:
            return
        bk_cfg = self.box_key_slots.get(slot_num)
        if not bk_cfg or not bk_cfg["enabled"].get():
            self.append_log(f"-> {slot_label}: Hộp & Chìa tắt (Bỏ qua).")
            return

        # 1. Mua Hộp Tinh Thể (Hộp 1, Hộp 2, Cả 2, hoặc Tắt) - mặc định 12 lần [+]
        box_choice = bk_cfg["buy_box_type"].get()
        if box_choice != "Tắt":
            if not self.engine.is_running:
                return
            self.append_log(f"-> {slot_label}: Mua Hộp Tinh Thể ({box_choice}, mặc định 12 lần [+])...")
            self.engine.run_mua_hop_tinh_the(box_type=box_choice, plus_clicks=12)

        # 2. Đổi Chìa từ Hộp Tinh Thể nếu được bật
        if bk_cfg["do_exchange"].get():
            if not self.engine.is_running:
                return
            k_map = {k: self._safe_int(bk_cfg[f"use_{k}"], 3) for k in ["l8", "t8", "s8", "h4", "k8", "d8", "q8", "v8"]}
            self.append_log(f"-> {slot_label}: Đổi chìa khóa từ Hộp Tinh Thể...")
            self.engine.run_mo_hop_doi_chia(keys_map=k_map)

        # 3. Dùng / Mở Chìa Khóa Raid trong Túi Đồ
        k_map_use = {k: self._safe_int(bk_cfg[f"use_{k}"], 3) for k in ["l8", "t8", "s8", "h4", "k8", "d8", "q8", "v8"]}
        has_keys = any(v > 0 for v in k_map_use.values())
        if has_keys:
            if not self.engine.is_running:
                return
            self.append_log(f"-> {slot_label}: Mở các Chìa Khóa Raid trong Túi Đồ...")
            self.engine.run_use_keys(keys_map=k_map_use)

    def run_box_key_all(self):
        """Chạy quy trình Hộp & Chìa cho tất cả các nhân vật được bật trong Tab Hộp & Chìa."""
        if self.engine.is_running:
            messagebox.showinfo("Đang chạy", "Tool đang chạy!")
            return

        self.save_config()
        self.engine.lock_game_window()
        self.engine.is_running = True
        self.status_var.set("Đang chạy Hộp & Chìa 12 NV...")
        self.engine.set_speed_mode(self.speed_mode_var.get())

        def _worker():
            try:
                self.engine.activate_game_input()
                start_slot = max(1, self._safe_int(self.start_slot_var, 1))
                total_chars = self._safe_int(self.total_chars_var, 7)
                already_in_lobby = self.already_in_lobby_var.get()

                self.append_log("\n==============================================")
                self.append_log(f"   BẮT ĐẦU CHẠY HỘP & CHÌA TỪ SLOT {start_slot} ĐẾN {total_chars}   ")
                self.append_log("==============================================")

                is_first_character = already_in_lobby

                for slot_num in range(start_slot, total_chars + 1):
                    if not self.engine.is_running:
                        break

                    bk_cfg = self.box_key_slots.get(slot_num)
                    if not bk_cfg or not bk_cfg["enabled"].get():
                        self.append_log(f"-> Slot {slot_num}: Tắt Hộp & Chìa (Bỏ qua).")
                        continue

                    self.status_var.set(f"Hộp & Chìa Slot {slot_num}/{total_chars}")
                    self.append_log(f"\n>>>>>>>> HỘP & CHÌA: NHÂN VẬT SLOT {slot_num} <<<<<<<<")

                    if is_first_character:
                        self.append_log(f"-> Nhân vật Slot {slot_num} đang ở sẵn tại Sảnh (Không đổi NV)!")
                        is_first_character = False
                    else:
                        self.engine.switch_to_slot(slot_num, total_chars=total_chars, from_screen="lobby", is_direct_test=False)

                    self._execute_character_box_key(slot_num, f"Slot {slot_num}")
                    self.append_log(f"[OK] Xong Hộp & Chìa cho Slot {slot_num}!")

                self.append_log("\n==============================================")
                self.append_log("   HOÀN THÀNH HỘP & CHÌA CHO TẤT CẢ NHÂN VẬT! ")
                self.append_log("==============================================")
                messagebox.showinfo("Hoàn tất", "Đã chạy xong quy trình Hộp & Chìa cho các nhân vật được chọn!")
            except KeyboardInterrupt:
                self.append_log("\n[!] Đã dừng chương trình theo yêu cầu của bạn.")
            except Exception as e:
                self.append_log(f"\n[!] Lỗi phát sinh: {e}")
            finally:
                self.engine.is_running = False
                self.status_var.set("Sẵn sàng")

        self.worker_thread = threading.Thread(target=_worker, daemon=True)
        self.worker_thread.start()

    def run_box_key_current_slot(self):
        """Chạy quy trình Hộp & Chìa cho DUY NHẤT nhân vật hiện tại ở sảnh (theo slot test)."""
        if self.engine.is_running:
            messagebox.showinfo("Đang chạy", "Tool đang chạy!")
            return

        self.save_config()
        self.engine.lock_game_window()
        self.engine.is_running = True
        slot_ref = self._safe_int(self.test_slot_var, 1)
        self.status_var.set(f"Hộp & Chìa NV Hiện Tại (Slot {slot_ref})...")

        def _worker():
            try:
                self.engine.activate_game_input()
                self.append_log("\n==============================================")
                self.append_log(f"   CHẠY HỘP & CHÌA NV HIỆN TẠI (SLOT {slot_ref})  ")
                self.append_log("==============================================")
                self._execute_character_box_key(slot_ref, f"Slot {slot_ref} (Hiện tại)")
                self.append_log("\n[OK] Hoàn tất Hộp & Chìa cho nhân vật hiện tại!")
                messagebox.showinfo("Hoàn tất", f"Đã chạy xong Hộp & Chìa theo cấu hình Slot {slot_ref}!")
            except KeyboardInterrupt:
                self.append_log("\n[!] Đã dừng chương trình theo yêu cầu của bạn.")
            except Exception as e:
                self.append_log(f"\n[!] Lỗi phát sinh: {e}")
            finally:
                self.engine.is_running = False
                self.status_var.set("Sẵn sàng")

        self.worker_thread = threading.Thread(target=_worker, daemon=True)
        self.worker_thread.start()

    def _run_in_worker(self, target_fn, name="Task"):
        if self.engine.is_running:
            messagebox.showinfo("Đang chạy", "Một tác vụ khác đang chạy. Hãy chờ hoặc bấm Dừng.")
            return

        self.save_config()
        self.engine.lock_game_window()
        self.engine.is_running = True
        self.status_var.set(f"Đang chạy: {name}")
        self.engine.set_speed_mode(self.speed_mode_var.get())
        self.engine.filter_bots_cp_nt = self.filter_bots_cp_nt_var.get()

        def _w():
            try:
                self.engine.activate_game_input()
                target_fn()
            except KeyboardInterrupt:
                self.append_log(f"\n[!] Đã dừng {name}.")
            except Exception as e:
                self.append_log(f"\n[!] Lỗi khi chạy {name}: {e}")
            finally:
                self.engine.is_running = False
                self.status_var.set("Sẵn sàng")

        self.worker_thread = threading.Thread(target=_w, daemon=True)
        self.worker_thread.start()

    def run_test_switch(self, is_direct=False):
        slot = self.test_slot_var.get()
        total = self.total_chars_var.get()
        mode_str = "Trực Tiếp" if is_direct else "Thay Thế Vị Trí + Mắt Thần Sảnh"
        self._run_in_worker(
            lambda: self.engine.switch_to_slot(
                slot, total_chars=total, from_screen="lobby", is_direct_test=is_direct, use_lobby_detect=True
            ),
            f"Test Đổi Slot {slot} ({mode_str})"
        )

    def run_test_return_slot_1(self):
        self._run_in_worker(
            lambda: self.engine.return_to_slot_1(from_screen="lobby", drag_count=3),
            "Test Quay Về Slot 1 (Kéo lên đầu -> Vào Sảnh)"
        )

    def run_test_thuong_hoi(self):
        self._run_in_worker(
            self.engine.run_move_to_thuong_hoi,
            "Test Di Chuyển Đến Thương Hội & Mở Sạp"
        )

    def run_test_cay_clone_vang(self):
        def _run_gold():
            self.engine.blackbox_start("CayCloneVang")
            try:
                self.engine.run_cay_clone_vang_once()
            finally:
                self.engine.blackbox_stop()
        self._run_in_worker(_run_gold, "Cày Clone Vàng (Đại Tế Ác Hóa)")

    def run_test_50_clone(self):
        s2 = max(1, self._safe_int(self.clone_stage2_turns_var, 5))
        self._run_in_worker(lambda: self.engine.run_test_50_clone_once(stage2_turns=s2), "Test 50 Clone (Ngoại Ô -> Boss)")

    def _on_clone_idx_advance(self, next_idx):
        def _upd():
            self.clone_name_idx_var.set(next_idx)
            self.save_config()
        self.root.after(0, _upd)

    def start_50_clone_full(self):
        code = self.clone_invite_code_var.get().strip()
        s2 = max(1, self._safe_int(self.clone_stage2_turns_var, 5))
        base = self.clone_base_name_var.get().strip() or "tzu"
        idx = max(1, self._safe_int(self.clone_name_idx_var, 1))
        c1 = max(1, min(6, self._safe_int(self.clone_cici_start_var, 1)))
        c2 = max(c1, min(6, self._safe_int(self.clone_cici_end_var, 6)))
        self._run_in_worker(
            lambda: self.engine.run_50_clone_session(
                invite_code=code,
                stage2_turns=s2,
                base_name=base,
                start_idx=idx,
                cici_start=c1,
                cici_end=c2,
                on_clone_done=self._on_clone_idx_advance,
            ),
            f"50 Clone (Cici {c1}->{c2})"
        )

    def start_50_clone_from_naming(self):
        code = self.clone_invite_code_var.get().strip()
        s2 = max(1, self._safe_int(self.clone_stage2_turns_var, 5))
        base = self.clone_base_name_var.get().strip() or "tzu"
        idx = max(1, self._safe_int(self.clone_name_idx_var, 1))
        char_name = f"{base}{idx}"

        def _do():
            ok = self.engine.run_50_clone_from_naming(char_name=char_name, invite_code=code, stage2_turns=s2)
            if ok:
                self._on_clone_idx_advance(idx + 1)
            return ok

        self._run_in_worker(_do, f"50 Clone từ Đặt Tên ({char_name})")

    def run_test_relogin(self):
        self._run_in_worker(self.engine.exit_dungeon_to_lobby, "Thoát Ải Về Sảnh (Giữ Đúng NV Hiện Tại)")

    def run_test_mua_hop(self):
        slot_ref = self._safe_int(self.test_slot_var, 1)
        bk_cfg = self.box_key_slots.get(slot_ref, self.box_key_slots[1])
        box_choice = bk_cfg["buy_box_type"].get()
        if box_choice == "Tắt":
            box_choice = "Hộp 1"
        self._run_in_worker(
            lambda: self.engine.run_mua_hop_tinh_the(box_type=box_choice, plus_clicks=12),
            f"Test Mua Hộp Tinh Thể (Slot {slot_ref}: {box_choice})"
        )

    def run_test_mo_hop_doi_chia(self):
        slot_ref = self._safe_int(self.test_slot_var, 1)
        bk_cfg = self.box_key_slots.get(slot_ref, self.box_key_slots[1])
        k_map = {k: self._safe_int(bk_cfg[f"use_{k}"], 3) for k in ["l8", "t8", "s8", "h4", "k8", "d8", "q8", "v8"]}
        self._run_in_worker(
            lambda: self.engine.run_mo_hop_doi_chia(keys_map=k_map),
            f"Test Mở Hộp Đổi 8 Chìa Khóa (Slot {slot_ref})"
        )

    def run_test_use_keys(self):
        slot_ref = self._safe_int(self.test_slot_var, 1)
        bk_cfg = self.box_key_slots.get(slot_ref, self.box_key_slots[1])
        k_map = {k: self._safe_int(bk_cfg[f"use_{k}"], 3) for k in ["l8", "t8", "s8", "h4", "k8", "d8", "q8", "v8"]}
        self._run_in_worker(
            lambda: self.engine.run_use_keys(keys_map=k_map),
            f"Test Dùng / Mở 8 Chìa Khóa Raid (Slot {slot_ref})"
        )

    def run_test_ve_sap(self):
        self._run_in_worker(self.engine.run_use_ve_sap, "Test Dùng Vé Sạp")

    def run_test_ve_mat(self):
        self._run_in_worker(lambda: self.engine.run_use_ve_mat(ticket_count=5), "Test Dùng Vé Số (5 vé)")

    def run_test_navigate_green_zone(self):
        def _test_flow():
            self.engine.log("-> Test: Đi thẳng W 2.0s...")
            self.engine.move_forward(seconds=2.0)
            self.engine.step_into_portal()
        self._run_in_worker(_test_flow, "Test Đi Thẳng 2s + Quét Vào Ô Xanh")

    def run_test_enter_coi_hu_khong(self):
        self._run_in_worker(self.engine.run_enter_coi_hu_khong, "Test Vào Ải Cõi Hư Không (Khe Nứt)")

    def run_test_coi_hu_khong_stage1(self):
        self._run_in_worker(self.engine.run_coi_hu_khong_stage1, "Test Bật Ván Bay & Bay Bậc 1")

    def run_test_coi_hu_khong_to_cau_be(self):
        self._run_in_worker(self.engine.run_coi_hu_khong_to_cau_be, "Test Toàn Bộ Lộ Trình (Bục 1 -> Jalm -> Khu vực Boss 1)")

    def run_test_jalm_to_platform2(self):
        self._run_in_worker(self.engine.fly_from_jalm_to_platform2, "Test từ Jalm -> Boss 1 (W+A 2s, V 2s, W+Shift + D, Đợi 7.5s, Đợi 2s + Space + A 0.5s, Thả phím đợi 10s, V 2s, Space 0.8s, W 10s kèm A 1s ở giây 3)")

    def run_test_boss1_to_boss2(self):
        self._run_in_worker(self.engine.move_from_boss1_to_boss2, "Test Sau Boss 1 (Chạy 20s -> Đợi 3s -> D 1.5s -> Chạy 5s -> Đợi 10s -> Vào giữa 2s -> Đợi 10s -> W 1.5s)")

    def run_test_chk_exit(self):
        self._run_in_worker(self.engine.finish_coi_hu_khong_boss2_and_exit, "Test Thoát Ải Sau Boss 2 (Tap W 25s -> Spam thoát ải -> Chờ sảnh ổn định)")

    def run_test_chk(self):
        self._run_in_worker(
            lambda: self.engine.run_coi_hu_khong_once(use_victory_detect=True, use_new_jalm_route=False),
            "Test Đi 1 Khe Nứt (Nhận Diện Chiến Thắng)"
        )

    def run_test_coi_smart(self):
        def _run_smart():
            self.engine.blackbox_start("TestCoiMatThan")
            try:
                self.engine.run_coi_smart_vision_test()
            finally:
                self.engine.blackbox_stop()
        self._run_in_worker(_run_smart, "Test Cõi Mắt Thần (Lộ Trình Mới)")

    def run_calibrate_camera(self):
        def _cal():
            if self.engine.calibrate_camera():
                self.save_config()
                self.append_log("-> Đã lưu thông số Camera vào seria_v2_config.json!")
        self._run_in_worker(_cal, "Hiệu Chỉnh Camera (Đo 360° tại Sảnh)")

    def run_test_cp(self):
        self._run_in_worker(
            lambda: self.engine.run_chinh_phat_once(use_reward_detect=True),
            "Test Đi 1 Chinh Phạt (Nhận Diện Bảng Thưởng)"
        )

    def run_test_nt(self):
        self._run_in_worker(
            lambda: self.engine.run_nguc_toi_once(use_reward_detect=True),
            "Test Đi 1 Ngục Tối (Nhận Diện Bảng Thưởng)"
        )

    def run_test_daily(self):
        def _do_daily():
            if self.daily_opts["phuc_loi"].get(): self.engine.run_daily_phuc_loi()
            if self.daily_opts["pin"].get(): self.engine.run_daily_pin()
            if self.daily_opts["ham_doi"].get(): self.engine.run_daily_ham_doi()
            if self.daily_opts["thu"].get(): self.engine.run_daily_thu()
            if self.daily_opts["kho"].get(): self.engine.run_daily_kho()
            if self.daily_opts["so_tay"].get(): self.engine.run_daily_so_tay()
            if self.daily_opts.get("ve_sap", None) and self.daily_opts["ve_sap"].get():
                self.engine.run_use_ve_sap()
            if self.daily_opts.get("ve_so", None) and self.daily_opts["ve_so"].get():
                self.engine.run_use_ve_mat(ticket_count=5)
            if self.daily_opts.get("open_keys", None) and self.daily_opts["open_keys"].get():
                s_num = self._safe_int(self.test_slot_var, 1)
                self._execute_character_box_key(s_num, f"Slot {s_num}")
            if self.daily_opts.get("gui_ban_vang", None) and self.daily_opts["gui_ban_vang"].get():
                self.engine.run_daily_gui_ban_vang(sell_times=8, gold_amount=self.gui_ban_vang_amount_var.get())
            if self.daily_opts.get("mua_giay_phep", None) and self.daily_opts["mua_giay_phep"].get():
                self.engine.run_daily_mua_giay_phep(cp_qty=35, nt_qty=28)
            if self.daily_opts.get("cay_clone_vang", None) and self.daily_opts["cay_clone_vang"].get():
                g_times = max(1, self._safe_int(self.cay_clone_vang_times_var, 1))
                s_num = self._safe_int(self.test_slot_var, 1)
                self._run_stage_turns(f"Slot {s_num}", "Cày Clone Vàng", g_times, self.engine.run_cay_clone_vang_once)
            if self.daily_opts.get("cay_clone_vang_ld", None) and self.daily_opts["cay_clone_vang_ld"].get():
                ld_times = max(1, self._safe_int(self.cay_clone_vang_ld_times_var, 1))
                ld_cnt = max(1, min(3, self._safe_int(self.cay_clone_vang_ld_count_var, 1)))
                self.engine.run_cay_clone_vang_ld_session(total_turns=ld_times, ld_count=ld_cnt)
        self._run_in_worker(_do_daily, "Test Daily")

    def _run_stage_turns(self, slot_label, stage_label, total_turns, run_once_fn):
        """Chạy đủ số lượt ải; tự chạy lại tối đa 2 lần/lượt nếu vừa xong bị hiện Sổ Tay Trưởng Thành."""
        completed = 0
        book_retries = 0
        while completed < total_turns and self.engine.is_running:
            current_turn = completed + 1
            self.append_log(f"-> {slot_label}: {stage_label} Bot 4 Người ({current_turn}/{total_turns})...")
            self.engine.so_tay_detected_during_exit = False
            if run_once_fn():
                time.sleep(0.5)
                ok_book, sc_book = self.engine.is_so_tay_truong_thanh_open(threshold=0.68)
                saw_book = ok_book or self.engine.so_tay_detected_during_exit
                self.engine.so_tay_detected_during_exit = False
                if saw_book:
                    if ok_book:
                        self.engine._close_so_tay_truong_thanh()
                    if book_retries < 2:
                        book_retries += 1
                        self.append_log(
                            f"-> [!] Phát hiện [Sổ Tay Trưởng Thành] (score={sc_book:.2f}) -> "
                            f"Lượt {current_turn}/{total_turns} chưa xong, chạy lại lượt này (lần {book_retries}/2)!"
                        )
                        continue
                    self.append_log(
                        f"-> [!] Đã thử lại {book_retries} lần cho lượt {current_turn}/{total_turns} nhưng vẫn hiện [Sổ Tay Trưởng Thành] -> Bỏ qua để tránh kẹt!"
                    )
                completed += 1
                book_retries = 0
            else:
                self.append_log(f"-> [Giữ nguyên lượt {current_turn}/{total_turns}] Chưa ghép được 4 Bot, vào lại lượt này...")
                time.sleep(1.0)

    def _slot_has_phase_task(self, cfg, phase_key):
        """Kiểm tra 1 slot có đang bật và có tác vụ cho giai đoạn `phase_key` hay không."""
        if not cfg or not cfg["enabled"].get():
            return False
        if phase_key == "cp":
            return bool(cfg["do_cp"].get() and self._safe_int(cfg["cp_times"], 0) > 0)
        if phase_key == "nt":
            return bool(cfg["do_nt"].get() and self._safe_int(cfg["nt_times"], 0) > 0)
        if phase_key == "chk":
            return bool(cfg.get("do_chk", None) and cfg["do_chk"].get() and self._safe_int(cfg["chk_times"], 0) > 0)
        if phase_key == "daily":
            return bool(cfg["do_daily"].get())
        return False

    def _maybe_buy_permits_once(self, slot_label, slot_num, bought_permit_slots, reason="Đi Ải"):
        """Mua Giấy Phép (Chinh Phạt x35 & Ngục Tối x28) tối đa 1 lần duy nhất cho mỗi nhân vật nếu mục này đang bật."""
        if not self.engine.is_running:
            return
        if not (self.daily_opts.get("mua_giay_phep", None) and self.daily_opts["mua_giay_phep"].get()):
            return
        s_key = slot_num if slot_num is not None else 1
        if bought_permit_slots is not None and s_key in bought_permit_slots:
            return
        self.append_log(f"-> {slot_label}: [Mua Giấy Phép - {reason}] Mua Chinh Phạt x35 & Ngục Tối x28 (1 lần duy nhất)...")
        self.engine.run_daily_mua_giay_phep(cp_qty=35, nt_qty=28)
        if bought_permit_slots is not None:
            bought_permit_slots.add(s_key)

    def _execute_character_phase(self, slot_label, cfg, phase_key, slot_num=None, bought_permit_slots=None):
        """Thực thi DUY NHẤT 1 giai đoạn (cp / nt / chk / daily) cho nhân vật hiện tại."""
        if not self.engine.is_running:
            return

        if phase_key == "cp":
            if cfg["do_cp"].get():
                cp_times = self._safe_int(cfg["cp_times"], 0)
                if cp_times > 0:
                    self._maybe_buy_permits_once(slot_label, slot_num, bought_permit_slots, reason="Trước Chinh Phạt")
                    self._run_stage_turns(slot_label, "Chinh Phạt", cp_times, self.engine.run_chinh_phat_once)
            return

        if phase_key == "nt":
            if cfg["do_nt"].get():
                nt_times = self._safe_int(cfg["nt_times"], 0)
                if nt_times > 0:
                    self._maybe_buy_permits_once(slot_label, slot_num, bought_permit_slots, reason="Trước Ngục Tối")
                    self._run_stage_turns(slot_label, "Ngục Tối", nt_times, self.engine.run_nguc_toi_once)
            return

        if phase_key == "chk":
            # Cõi Hư Không không cần vé -> không mua giấy phép trước khi đi Cõi
            if cfg.get("do_chk", None) and cfg["do_chk"].get():
                chk_times = self._safe_int(cfg["chk_times"], 0)
                self._run_stage_turns(slot_label, "Cõi Hư Không", chk_times, self.engine.run_coi_hu_khong_once)
            return

        if phase_key == "daily":
            if not cfg["do_daily"].get():
                return
            self.append_log(f"-> {slot_label}: Thực hiện chuỗi Daily tổng hợp...")
            if self.daily_opts["phuc_loi"].get(): self.engine.run_daily_phuc_loi()
            if self.daily_opts["pin"].get(): self.engine.run_daily_pin()
            if self.daily_opts["ham_doi"].get(): self.engine.run_daily_ham_doi()
            if self.daily_opts["thu"].get(): self.engine.run_daily_thu()
            if self.daily_opts["kho"].get(): self.engine.run_daily_kho()
            if self.daily_opts["so_tay"].get(): self.engine.run_daily_so_tay()
            if self.daily_opts.get("ve_sap", None) and self.daily_opts["ve_sap"].get():
                if self.engine.is_running:
                    self.append_log(f"-> {slot_label}: [Daily] Dùng Vé Sạp...")
                    self.engine.run_use_ve_sap()
            if self.daily_opts.get("ve_so", None) and self.daily_opts["ve_so"].get():
                if self.engine.is_running:
                    self.append_log(f"-> {slot_label}: [Daily] Dùng 5 Vé Số (Vé Mật Thất Lạc)...")
                    self.engine.run_use_ve_mat(ticket_count=5)
            if self.daily_opts.get("open_keys", None) and self.daily_opts["open_keys"].get():
                if self.engine.is_running:
                    self.append_log(f"-> {slot_label}: [Daily] Mở Hộp Đổi Chìa Khóa Raid...")
                    s_num = slot_num if slot_num is not None else 1
                    self._execute_character_box_key(s_num, slot_label)
            if self.daily_opts.get("gui_ban_vang", None) and self.daily_opts["gui_ban_vang"].get():
                if self.engine.is_running:
                    g_amt = self.gui_ban_vang_amount_var.get()
                    self.append_log(f"-> {slot_label}: [Daily] Gửi Bán Vàng ({g_amt} x8)...")
                    self.engine.run_daily_gui_ban_vang(sell_times=8, gold_amount=g_amt)
            if self.daily_opts.get("mua_giay_phep", None) and self.daily_opts["mua_giay_phep"].get():
                s_key = slot_num if slot_num is not None else 1
                if bought_permit_slots is not None and s_key in bought_permit_slots:
                    self.append_log(f"-> {slot_label}: [Daily] Đã mua Giấy Phép trước khi đi ải (Bỏ qua không mua lại).")
                else:
                    self._maybe_buy_permits_once(slot_label, slot_num, bought_permit_slots, reason="Daily")
            if self.daily_opts.get("cay_clone_vang", None) and self.daily_opts["cay_clone_vang"].get():
                if self.engine.is_running:
                    g_times = max(1, self._safe_int(self.cay_clone_vang_times_var, 1))
                    self._run_stage_turns(slot_label, "Cày Clone Vàng", g_times, self.engine.run_cay_clone_vang_once)
            if self.daily_opts.get("cay_clone_vang_ld", None) and self.daily_opts["cay_clone_vang_ld"].get():
                if self.engine.is_running:
                    ld_times = max(1, self._safe_int(self.cay_clone_vang_ld_times_var, 1))
                    ld_cnt = max(1, min(3, self._safe_int(self.cay_clone_vang_ld_count_var, 1)))
                    self.engine.run_cay_clone_vang_ld_session(total_turns=ld_times, ld_count=ld_cnt)

    def _execute_character_plan(self, slot_label, cfg, slot_num=None):
        """Thực thi toàn bộ tác vụ đã bật cho 1 nhân vật: Chinh Phạt, Ngục Tối, Cõi Hư Không, Daily (dùng cho Chạy NV Hiện Tại)."""
        bought_permit_slots = set()
        for phase_key in ("cp", "nt", "chk", "daily"):
            if not self.engine.is_running:
                break
            self._execute_character_phase(
                slot_label, cfg, phase_key, slot_num=slot_num, bought_permit_slots=bought_permit_slots
            )

    # --------------------------------------------------------------------------
    # CHẠY RIÊNG NHÂN VẬT HIỆN TẠI (ĐANG Ở SẴN SẢNH - KHÔNG ĐỔI SLOT)
    # --------------------------------------------------------------------------
    def start_current_character_only(self):
        """
        Chạy toàn bộ tiến trình (Chinh Phạt, Ngục Tối, Daily, Vé Sạp, Vé Số) cho DUY NHẤT
        nhân vật hiện tại đang ở sẵn trong Sảnh Chính (TUYỆT ĐỐI KHÔNG ĐỔI NHÂN VẬT).
        """
        if self.engine.is_running:
            messagebox.showinfo("Đang chạy", "Tool đang chạy!")
            return

        self.save_config()
        self.engine.lock_game_window()
        self.engine.is_running = True
        self.engine.blackbox_start("CurrentChar")
        self.engine.set_speed_mode(self.speed_mode_var.get())
        self.engine.filter_bots_cp_nt = self.filter_bots_cp_nt_var.get()
        self.status_var.set("Đang chạy NV hiện tại...")

        def _current_worker():
            try:
                self.engine.activate_game_input()
                self.append_log("\n==============================================")
                self.append_log("   CHẠY RIÊNG NHÂN VẬT HIỆN TẠI (ĐANG Ở SẢNH) ")
                self.append_log("==============================================")

                slot_ref = self._safe_int(self.test_slot_var, 1)
                cfg = self.slot_vars.get(slot_ref, self.slot_vars[1])
                daily_items = []
                if self.daily_opts["phuc_loi"].get(): daily_items.append("Phúc Lợi")
                if self.daily_opts["pin"].get(): daily_items.append("Pin")
                if self.daily_opts["ham_doi"].get(): daily_items.append("Hạm Đội")
                if self.daily_opts["thu"].get(): daily_items.append("Thư")
                if self.daily_opts["kho"].get(): daily_items.append("Kho")
                if self.daily_opts["so_tay"].get(): daily_items.append("Sổ Tay")
                if self.daily_opts.get("ve_sap", None) and self.daily_opts["ve_sap"].get(): daily_items.append("Vé Sạp")
                if self.daily_opts.get("ve_so", None) and self.daily_opts["ve_so"].get(): daily_items.append("Vé Số")
                if self.daily_opts.get("open_keys", None) and self.daily_opts["open_keys"].get(): daily_items.append("Mở Chìa")
                if self.daily_opts.get("gui_ban_vang", None) and self.daily_opts["gui_ban_vang"].get(): daily_items.append("Gửi Bán Vàng")
                if self.daily_opts.get("mua_giay_phep", None) and self.daily_opts["mua_giay_phep"].get(): daily_items.append("Mua Giấy Phép")
                self.append_log(
                    f"-> Áp dụng cấu hình theo Slot {slot_ref}: "
                    f"CP={self._safe_int(cfg['cp_times'], 0)}, "
                    f"NT={self._safe_int(cfg['nt_times'], 0)}, "
                    f"Daily={cfg['do_daily'].get()} ({', '.join(daily_items)})..."
                )

                self._execute_character_plan(f"Slot {slot_ref} (Hiện tại)", cfg, slot_num=slot_ref)

                self.append_log("\n==============================================")
                self.append_log("   HOÀN THÀNH TIẾN TRÌNH NHÂN VẬT HIỆN TẠI!   ")
                self.append_log("==============================================")
                messagebox.showinfo("Hoàn tất", "Đã hoàn thành toàn bộ tiến trình cho nhân vật hiện tại!")

            except KeyboardInterrupt:
                self.append_log("\n[!] Đã dừng chương trình theo yêu cầu của bạn.")
            except Exception as e:
                self.append_log(f"\n[!] Lỗi phát sinh: {e}")
            finally:
                self.engine.is_running = False
                self.engine.blackbox_stop()
                self.status_var.set("Sẵn sàng")

        self.worker_thread = threading.Thread(target=_current_worker, daemon=True)
        self.worker_thread.start()

    # --------------------------------------------------------------------------
    # CHUỖI FULL AUTO HOÀN CHỈNH CHO TỪNG NHÂN VẬT (XONG HẾT TỪNG CON RỒI ĐỔI)
    # --------------------------------------------------------------------------
    def start_full_auto(self):
        if self.engine.is_running:
            messagebox.showinfo("Đang chạy", "Tool đang chạy!")
            return

        self.save_config()
        self.engine.lock_game_window()
        self.engine.is_running = True
        self.engine.blackbox_start("FullAuto")
        self.engine.set_speed_mode(self.speed_mode_var.get())
        self.engine.filter_bots_cp_nt = self.filter_bots_cp_nt_var.get()
        self.status_var.set("Đang chạy Full Auto...")

        def _full_worker():
            try:
                self.engine.activate_game_input()
                start_slot = max(1, self._safe_int(self.start_slot_var, 1))
                total_chars = self._safe_int(self.total_chars_var, 7)
                already_in_lobby = self.already_in_lobby_var.get()

                self.append_log("\n==============================================")
                self.append_log(f"   BẮT ĐẦU CHẠY FULL AUTO (SLOT {start_slot} -> SLOT {total_chars})   ")
                self.append_log("   Thứ tự mỗi NV: Chinh Phạt -> Ngục Tối -> Cõi -> Daily")
                if already_in_lobby:
                    self.append_log(f"   -> Đang ở sẵn NV Slot {start_slot} tại Sảnh (Không đổi ở con đầu)")
                self.append_log("==============================================")

                is_first_character = already_in_lobby
                for slot_num in range(start_slot, total_chars + 1):
                    if not self.engine.is_running:
                        break
                    cfg = self.slot_vars.get(slot_num)
                    if not cfg or not cfg["enabled"].get():
                        self.append_log(f"-> Slot {slot_num}: Tắt (Bỏ qua).")
                        continue

                    self.status_var.set(f"Đang làm NV Slot {slot_num}/{total_chars}")
                    self.append_log(f"\n>>>>>>>> BẮT ĐẦU NHÂN VẬT SLOT {slot_num} <<<<<<<<")

                    if is_first_character:
                        self.append_log(f"-> Nhân vật Slot {slot_num} đang ở sẵn tại Sảnh. Bắt đầu chạy ngay!")
                        is_first_character = False
                    else:
                        self.engine.switch_to_slot(slot_num, total_chars=total_chars, from_screen="lobby", is_direct_test=False)

                    self._execute_character_plan(f"Slot {slot_num}", cfg, slot_num=slot_num)
                    self.append_log(f"[OK] XONG TOÀN BỘ CÁC TIẾN TRÌNH CỦA NHÂN VẬT SLOT {slot_num}!")

                self.append_log("\n==============================================")
                self.append_log("       HOÀN TẤT TẤT CẢ CÁC NHÂN VẬT!          ")
                self.append_log("==============================================")
                messagebox.showinfo("Hoàn tất", "Đã chạy xong tất cả các nhân vật được chọn!")

            except KeyboardInterrupt:
                self.append_log("\n[!] Đã dừng chương trình theo yêu cầu của bạn.")
            except Exception as e:
                self.append_log(f"\n[!] Lỗi ngoài dự tính: {e}")
            finally:
                self.engine.is_running = False
                self.engine.blackbox_stop()
                self.status_var.set("Sẵn sàng")

        self.worker_thread = threading.Thread(target=_full_worker, daemon=True)
        self.worker_thread.start()

    def stop_auto(self):
        self.engine.is_running = False
        self.engine.blackbox_stop()
        self.engine.is_paused = False
        self.status_var.set("Đã dừng")
        self.append_log("\n[!] Bấm dừng khẩn cấp.")


def start_gui():
    root = tk.Tk()
    app = AutoSeriaV2App(root)
    root.mainloop()

if __name__ == "__main__":
    start_gui()
