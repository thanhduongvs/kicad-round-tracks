import math
import os
import time
from copy import deepcopy
from typing import Set
from PySide6.QtWidgets import (QMainWindow, QMessageBox, QHeaderView, 
                               QTableView, QProgressDialog, QApplication)
from PySide6.QtCore import QTimer, Qt
from gui import Ui_MainWindow
from tablemodel import TableModel
from version import version
from kipy import KiCad
from kipy.errors import ConnectionError
from kipy.board_types import ArcTrack, Track, PadType, BoardLayer
from kipy.geometry import Vector2
from kipy.util import from_mm
from utils import (
    getTrackAngle,
    getTrackAngleDifference,
    reverseTrack,
    shortenTrack,
    similarPoints,
    withinPad,
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        self.setWindowTitle(f"Round Tracks v{version}")

        # Khởi tạo API KiCad
        self.kicad = KiCad()
        #self.board = None

        # Khởi tạo Model 4 cột
        self.tablemodel = TableModel()
        self.ui.tableView.setModel(self.tablemodel)
        
        # Tùy chỉnh độ rộng các cột
        header = self.ui.tableView.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)           
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  
        
        self.ui.tableView.verticalHeader().setVisible(False)
        self.ui.tableView.setSelectionBehavior(QTableView.SelectRows)
        self.ui.tableView.setAlternatingRowColors(True)

        # Kết nối tín hiệu
        self.ui.buttonRun.clicked.connect(self.button_run_clicked)
        self.ui.buttonClose.clicked.connect(self.close)
        self.ui.buttonUnround.clicked.connect(self.button_unround_clicked)
        
        # Delay 500ms
        QTimer.singleShot(500, self.load_initial_data)

    def load_initial_data(self):
        try:
            #self.board = self.kicad.get_board()
            self.allTracks = self.kicad.get_board().get_tracks()
            self.allVias = self.kicad.get_board().get_vias()
            self.allPads = self.kicad.get_board().get_pads()
            version_info = self.kicad.get_version()
            self.ui.statusbar.showMessage(f"Connected to KiCad {version_info}")
            
            netclasses_config = {
                "Default": {"do_round": True, "scaling": 2.0, "passes": 3}
            }
            
            try:
                project = self.kicad.get_project(self.kicad.get_board().document)
                for net_class in project.get_net_classes():
                    netclasses_config[net_class.name] = {"do_round": True, "scaling": 2.0, "passes": 3}
            except Exception as e:
                print(f"Error fetching net classes: {e}")

            self.tablemodel.set_netclasses(netclasses_config)

        except ConnectionError:
            self.ui.statusbar.showMessage("Failed to connect to KiCad")
            QMessageBox.warning(self, "Connection Error", "Could not connect to KiCad. Make sure the PCB editor is open.")

    def button_run_clicked(self):
        if not self.kicad.get_board():
            QMessageBox.warning(self, "Error", "No active board connected.")
            return

        config_data = self.tablemodel.get_data()
        create_new_file = self.ui.checkCreate.isChecked()
        
        # 1. Ép cứng luôn dùng Native Fillets (ArcTrack), bỏ qua checkbox trên UI
        use_native_fillets = True 
        avoid_junctions = self.ui.checkIgnore.isChecked()

        
        start = time.time()
        self.ui.buttonRun.setText("Working...")
        self.ui.buttonRun.setEnabled(False)

        # Progress Dialog
        self.prog = QProgressDialog("Starting...", "Cancel", 0, 0, self)
        self.prog.setWindowTitle("Processing")
        self.prog.setWindowModality(Qt.WindowModal)
        self.prog.setMinimumDuration(0)
        self.prog.show()

        if create_new_file:
            basefilename = os.path.join(
                self.kicad.get_board().document.project.path,
                os.path.splitext(self.kicad.get_board().document.board_filename)[0],
            )
            if basefilename.endswith("-rounded"):
                basefilename = basefilename[: -len("-rounded")]
            new_name = basefilename + "-rounded.kicad_pcb"
            self.kicad.get_board().save_as(new_name)

        anySelected = False
        self.selected = []
        try:
            self.selected = self.kicad.get_board().get_selection()
            for item in self.selected:
                if isinstance(item, Track):
                    anySelected = True
                    break
        except Exception as e:
            print(f"Lưu ý: Không thể lấy vùng chọn từ KiCad. Sẽ bo góc toàn bộ board.")

        commit = self.kicad.get_board().begin_commit()

        # 2. Rút gọn vòng lặp, CHỈ gọi addIntermediateTracks với native=True
        for classname, config in config_data.items():
            if self.prog.wasCanceled():
                break

            if config["do_round"]:
                # Gọi thẳng hàm tạo ArcTrack, bỏ phần vòng lặp Passes cũ
                self.addIntermediateTracks(
                    scaling=config["scaling"],
                    netclass=classname,
                    native=True, # <--- Quan trọng: Ép logic nhảy vào phần vẽ ArcTrack
                    onlySelection=anySelected,
                    avoid_junctions=avoid_junctions,
                )

        if not self.prog.wasCanceled():
            self.kicad.get_board().push_commit(commit, "Round Tracks")
            self.prog.setLabelText("Rebuilding zones...")
            QApplication.processEvents()
            
            try:
                self.kicad.get_board().refill_zones()
            except ConnectionError:
                pass
            
            dt = time.time() - start
            if dt > 0.1:
                QMessageBox.information(self, "Done", "Done, took {:.3f} seconds".format(dt))
        else:
            self.ui.statusbar.showMessage("Operation canceled.")

        self.prog.close()
        self.ui.buttonRun.setText("Run")
        self.ui.buttonRun.setEnabled(True)

    def button_unround_clicked(self):
        QMessageBox.information(self, "Unround", "Chức năng Unround chưa được triển khai.")

    def addIntermediateTracks(self, scaling=2.0,netclass=None, native=False,
        onlySelection=False, avoid_junctions=False, msg=""
    ):
        RADIUS = from_mm(scaling / (math.sin(math.pi / 4) + 1))

        nets = sorted(self.kicad.get_board().get_nets(netclass_filter=netclass), key = lambda net: net.code)
        tracksToRemove = []
        itemsToCreate = []
        tracksModified = []

        progressInterval = int(max(1, len(nets) / 100.0 ))
        lastReport = 0

        for net in nets:
            if self.prog.wasCanceled():
                return

            tracksInNet = [t for t in self.allTracks if t.net == net]
            viasInNet = [v for v in self.allVias if v.net == net]

            tracksPerLayer = {}
            viasPerLayer = {}
            for t in tracksInNet:
                layer = t.layer
                if layer not in tracksPerLayer:
                    tracksPerLayer[layer] = []
                tracksPerLayer[layer].append(t)

            for v in viasInNet:
                layerSet = set(v.padstack.layers)
                for layer in tracksPerLayer:
                    if layer in layerSet:
                        if layer not in viasPerLayer:
                            viasPerLayer[layer] = []
                        viasPerLayer[layer].append(v)

            padsInNet = []
            FCuPadsInNet = []
            BCuPadsInNet = []

            for p in self.allPads:
                if p.net == net and (not onlySelection or p in self.selected):
                    if p.pad_type in [PadType.PT_NPTH, PadType.PT_PTH]:
                        padsInNet.append(p)
                    else:
                        if BoardLayer.BL_B_Cu in set(p.padstack.layers):
                            BCuPadsInNet.append(p)
                        else:
                            FCuPadsInNet.append(p)

            for layer in tracksPerLayer:
                tracks = tracksPerLayer[layer]
                if layer in viasPerLayer:
                    vias = viasPerLayer[layer]
                    viaLocations = set([v.position for v in vias])
                else:
                    viaLocations = set()

                intersections: Set[Vector2] = set()
                for t1 in range(len(tracks)):
                    for t2 in range(t1 + 1, len(tracks)):
                        if tracks[t1].start == tracks[t2].start or tracks[t1].end == tracks[t2].start:
                            intersections.add(deepcopy(tracks[t2].start))
                        if tracks[t1].start == tracks[t2].end or tracks[t1].end == tracks[t2].end:
                            intersections.add(deepcopy(tracks[t2].end))

                trackLengths = {}
                for ip in intersections:
                    (newX, newY) = (ip.x, ip.y)
                    tracksHere = []
                    for t1 in tracks:
                        if similarPoints(t1.start, ip):
                            tracksHere.append(t1)
                        elif similarPoints(t1.end, ip):
                            reverseTrack(t1)
                            tracksHere.append(t1)
                            tracksModified.append(t1)

                    if len(tracksHere) == 0 or (avoid_junctions and len(tracksHere) > 2):
                        continue

                    skip = False
                    for t1 in tracksHere:
                        if isinstance(t1, ArcTrack) or ip in viaLocations:
                            skip = True
                            break

                    if skip: continue

                    pads_to_check = list(padsInNet)
                    if layer == BoardLayer.BL_F_Cu:
                        pads_to_check.extend(FCuPadsInNet)
                    elif layer == BoardLayer.BL_B_Cu:
                        pads_to_check.extend(BCuPadsInNet)

                    for p in pads_to_check:
                        # Kiểm tra 1: Tâm giao cắt trùng chính xác với tâm Pad (Snap)
                        if ip.x == p.position.x and ip.y == p.position.y:
                            skip = True
                            break
                        
                        # Kiểm tra 2: Điểm giao cắt nằm lọt thỏm trong diện tích hộp của Pad
                        try:
                            w = p.size.x / 2
                            h = p.size.y / 2
                            px, py = p.position.x, p.position.y
                            if (px - w <= ip.x <= px + w) and (py - h <= ip.y <= py + h):
                                skip = True
                                break
                        except AttributeError:
                            pass # Bỏ qua an toàn nếu thông số API thay đổi

                    if skip: continue

                    shortest = -1
                    for t1 in tracksHere:
                        if id(t1) not in trackLengths:
                            trackLengths[id(t1)] = t1.length()
                        if shortest == -1 or trackLengths[id(t1)] < trackLengths[id(shortest)]:
                            shortest = t1

                    tracksHere.sort(key=getTrackAngle)

                    if native:
                        # --- BẢN VÁ LỖI TÍNH TOÁN TIẾP TUYẾN CHÍNH XÁC ---
                        angles = []
                        D_actuals = []
                        for t1 in range(len(tracksHere)):
                            t_next = (t1 + 1) % len(tracksHere)
                            theta = getTrackAngleDifference(tracksHere[t1], tracksHere[t_next])
                            angles.append(theta)

                        target_R = from_mm(scaling)
                        shortest_len = trackLengths[id(shortest)]
                        
                        # 1. Tính toán khoảng cách rút ngắn (D) chuẩn xác bằng lượng giác
                        for t1 in range(len(tracksHere)):
                            alpha_half = angles[t1] / 2.0
                            # Bỏ qua nếu góc quá thẳng hoặc quá gập
                            if alpha_half < 0.05 or alpha_half > (math.pi/2 - 0.05):
                                D_actuals.append(0)
                            else:
                                D_desired = target_R / math.tan(alpha_half)
                                # Khống chế cắt tối đa 49% chiều dài track để không nuốt mất track
                                D_actuals.append(min(D_desired, shortest_len * 0.49))

                        # 2. Rút ngắn track để chừa chỗ cho cung tròn
                        for t1 in range(len(tracksHere)):
                            D = D_actuals[t1]
                            if D > 0:
                                if shortenTrack(tracksHere[t1], D):
                                    tracksToRemove.append(tracksHere[t1])
                                else:
                                    tracksModified.append(tracksHere[t1])

                        # 3. Tính toán hình học để vẽ Arc hoàn hảo
                        for t1 in range(len(tracksHere)):
                            if len(tracksHere) == 2 and t1 == 1:
                                continue # Chỉ vẽ 1 arc cho trường hợp 2 track
                                
                            t_next = (t1 + 1) % len(tracksHere)
                            
                            if D_actuals[t1] == 0:
                                continue

                            # Lấy 2 điểm đầu mút SAU KHI cắt (chắc chắn 100% khớp toạ độ)
                            P1 = tracksHere[t1].start
                            P2 = tracksHere[t_next].start
                            
                            # Tính góc của 2 track
                            theta1 = getTrackAngle(tracksHere[t1])
                            theta2 = getTrackAngle(tracksHere[t_next])
                            
                            # Tính vector pháp tuyến (vuông góc với track)
                            dx1 = -math.sin(theta1)
                            dy1 = math.cos(theta1)
                            dx2 = -math.sin(theta2)
                            dy2 = math.cos(theta2)
                            
                            # Tìm TÂM ĐƯỜNG TRÒN (C) bằng giao điểm 2 đường pháp tuyến
                            det = dx2 * dy1 - dx1 * dy2
                            if abs(det) < 1e-6:
                                continue 
                                
                            diff_x = P2.x - P1.x
                            diff_y = P2.y - P1.y
                            
                            t_1 = (dx2 * diff_y - dy2 * diff_x) / det
                            Cx = P1.x + t_1 * dx1
                            Cy = P1.y + t_1 * dy1
                            
                            # Tính bán kính thực tế tới Tâm
                            vec1_x = P1.x - Cx
                            vec1_y = P1.y - Cy
                            vec2_x = P2.x - Cx
                            vec2_y = P2.y - Cy
                            
                            R_actual = math.sqrt(vec1_x**2 + vec1_y**2)
                            
                            # Tìm ĐIỂM GIỮA (Mid Point) của đường cong để đưa cho KiCad
                            vm_x = vec1_x + vec2_x
                            vm_y = vec1_y + vec2_y
                            Lm = math.sqrt(vm_x**2 + vm_y**2)
                            
                            if Lm < 1e-6:
                                continue
                                
                            vm_x /= Lm
                            vm_y /= Lm
                            
                            Mx = Cx + R_actual * vm_x
                            My = Cy + R_actual * vm_y
                            
                            # Khởi tạo ArcTrack nối liền mạch
                            arc = ArcTrack()
                            arc.start = Vector2.from_xy(P1.x, P1.y) # Nối trực tiếp toạ độ int
                            arc.mid = Vector2.from_xy(int(Mx), int(My))
                            arc.end = Vector2.from_xy(P2.x, P2.y)
                            arc.width = tracksHere[t1].width
                            arc.layer = tracksHere[t1].layer
                            arc.net = tracksHere[t1].net
                            itemsToCreate.append(arc)
                    else:
                        for t1 in range(len(tracksHere)):
                            theta = math.pi / 2 - getTrackAngleDifference(tracksHere[t1], tracksHere[(t1 + 1) % len(tracksHere)]) / 2
                            f = 1 / (2 * math.cos(theta) + 2)
                            shortenTrack(tracksHere[t1], min(trackLengths[id(shortest)] * f, RADIUS))
                            tracksModified.append(tracksHere[t1])

                        for t1 in range(len(tracksHere)):
                            if not (len(tracksHere) == 2 and t1 == 1):
                                track = Track()
                                track.start = tracksHere[t1].start
                                track.end = tracksHere[(t1 + 1) % len(tracksHere)].start
                                track.width = tracksHere[t1].width
                                track.layer = tracksHere[t1].layer
                                track.net = tracksHere[t1].net
                                itemsToCreate.append(track)

            if net.code - lastReport > progressInterval:
                self.prog.setLabelText(f"Netclass: {netclass}, {net.code+1} of {len(nets)}{msg}")
                QApplication.processEvents() # Ép UI cập nhật liên tục để không bị treo
                lastReport = net.code

        createdItems = self.kicad.get_board().create_items(itemsToCreate)

        if onlySelection:
            self.kicad.get_board().add_to_selection(createdItems)

        self.kicad.get_board().update_items(tracksModified)
        self.kicad.get_board().remove_items(tracksToRemove)
