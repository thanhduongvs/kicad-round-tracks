from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex

class TableModel(QAbstractTableModel):
    def __init__(self, netclasses=None):
        super().__init__()
        # Cấu trúc dữ liệu nội bộ: [NetClass (str), Rounding (bool), Radius (str), Passes (str)]
        self._data = [] 
        self.headers = ["NetClass", "Rounding", "Radius (mm)", "Passes #"]
        
        if netclasses:
            self.set_netclasses(netclasses)

    def set_netclasses(self, netclasses_dict):
        """
        Nhận vào dict cấu hình: {'Default': {'do_round': True, 'scaling': 2.0, 'passes': 3}}
        """
        self.beginResetModel()
        self._data = []
        for name, config in netclasses_dict.items():
            self._data.append([
                name, 
                config.get('do_round', True), 
                str(config.get('scaling', 2.0)), 
                str(config.get('passes', 3))
            ])
        self.endResetModel()
    
    def get_data(self):
        """Trả về dict chứa cấu hình đã được người dùng chỉnh sửa để đưa vào action.py"""
        result = {}
        for row in self._data:
            result[row[0]] = {
                "do_round": row[1],
                "scaling": float(row[2]) if self._is_float(row[2]) else 2.0,
                "passes": int(row[3]) if str(row[3]).isdigit() else 3
            }
        return result

    def _is_float(self, string):
        try:
            float(string)
            return True
        except ValueError:
            return False

    def rowCount(self, parent=QModelIndex()):
        return len(self._data)

    def columnCount(self, parent=QModelIndex()):
        return len(self.headers)

    def data(self, index, role):
        if not index.isValid():
            return None

        row = index.row()
        col = index.column()

        # Hiển thị text hoặc khi người dùng đang edit
        if role in (Qt.DisplayRole, Qt.EditRole):
            if col == 0: return self._data[row][0]      # NetClass
            if col == 2: return str(self._data[row][2]) # Radius
            if col == 3: return str(self._data[row][3]) # Passes

        # Hiển thị Checkbox cho cột 1
        if role == Qt.CheckStateRole and col == 1:
            return Qt.Checked if self._data[row][1] else Qt.Unchecked

        # Căn giữa text
        if role == Qt.TextAlignmentRole:
            return Qt.AlignCenter
            
        return None

    def setData(self, index, value, role):
        if not index.isValid():
            return False
            
        row = index.row()
        col = index.column()

        # Cập nhật trạng thái Checkbox
        if role == Qt.CheckStateRole and col == 1:
            self._data[row][1] = (value == Qt.Checked.value)
            self.dataChanged.emit(index, index, [role])
            return True
        
        # Cập nhật giá trị Text khi Edit
        if role == Qt.EditRole:
            if col in [2, 3]:
                self._data[row][col] = value
                self.dataChanged.emit(index, index, [role])
                return True

        return False

    def flags(self, index):
        flags = super().flags(index)
        col = index.column()
        
        if col == 1: # Cột Rounding: Cho phép tick
            flags |= Qt.ItemIsUserCheckable | Qt.ItemIsEnabled
        elif col in [2, 3]: # Cột Radius & Passes: Cho phép gõ chữ
            flags |= Qt.ItemIsEditable | Qt.ItemIsEnabled
        else: # Cột Netclass: Chỉ đọc
            flags |= Qt.ItemIsEnabled
            
        return flags

    def headerData(self, section, orientation, role):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            if section < len(self.headers):
                return self.headers[section]
        return None