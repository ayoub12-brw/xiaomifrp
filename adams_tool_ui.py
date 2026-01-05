import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QTextEdit, QTableWidget, QTableWidgetItem,
    QProgressBar, QTabWidget, QGroupBox, QComboBox, QCheckBox, QFileDialog, QFrame, QStyle, QMessageBox, QStatusBar
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class HanoverToolUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Hanover Tool [ Welcome tester ]')
        self.resize(950, 600)
        self.setStyleSheet('background-color: #23242a; color: #e0e0e0;')
        self.status_bar = QStatusBar()
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        self.main_layout.setSpacing(6)

        # Logs widget (shared)
        self.logs = QTextEdit()
        self.logs.setReadOnly(True)
        self.logs.setStyleSheet('background: #18191d; color: #00e6e6; font-size: 15px; border-radius: 6px;')
        self.logs.setHtml('<span style="color:#00e6e6;">Logging in <span style="color:#00ff99;">test@gmail.com</span> ... <span style="color:#00ff99;">Ok</span><br>Getting Supported Models...<span style="color:#00ff99;">Ok</span><br><br><span style="color:#00e6e6; font-size:18px;">SERVER STATUS</span><br><br>'
            'QUALCOMM FIRMWARE FLASH ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'MEDIATEK FIRMWARE FLASH ... <span style="color:#0099ff;">[1 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'FASTBOOT TO EDL ... <span style="color:#0099ff;">[1 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'MI ASSISTANT FRP ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'REALME LOGIN ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'ONEPLUS LOGIN ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span>'
        )

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet('QTabBar::tab { background: #23242a; color: #00e6e6; font-weight: bold; min-width: 110px; min-height: 28px; } QTabBar::tab:selected { background: #18191d; color: #fff; }')
        self.tabs.addTab(self.create_flash_tab(), 'Flash FW')
        self.tabs.addTab(self.create_operations_tab(), 'Operations')
        self.tabs.addTab(self.create_mi_assistant_tab(), 'Mi Assistant')
        self.tabs.addTab(self.create_oplus_login_tab(), 'Oplus Login')
        self.tabs.addTab(self.create_login_tab(), 'User Login')
        self.tabs.addTab(self.create_register_tab(), 'User Register')
        self.tabs.addTab(QWidget(), 'Server Status')

        self.main_layout.addWidget(self.tabs)

        # Status bar
        self.status_bar = QStatusBar()
        self.main_layout.addWidget(self.status_bar)

        # Progress & Credits
        bottom_layout = QHBoxLayout()
        self.progress = QProgressBar()
        self.progress.setValue(100)
        self.progress.setFormat('100 %')
        self.progress.setStyleSheet('QProgressBar { background: #18191d; color: #00e6e6; border-radius: 6px; height: 18px; } QProgressBar::chunk { background: #0099ff; }')
        self.progress.setTextVisible(True)
        bottom_layout.addWidget(self.progress)
        self.credits_label = QLabel('Available Credits | 5')
        self.credits_label.setStyleSheet('color: #b3b3b3; font-weight: bold; margin-left: 12px;')
        bottom_layout.addWidget(self.credits_label)
        # زر تحديث الرصيد
        self.refresh_credits_btn = QPushButton('تحديث الرصيد')
        self.refresh_credits_btn.setStyleSheet('background: #23242a; color: #00e6e6; font-weight: bold; border-radius: 6px; padding: 4px 12px; border: 1px solid #00e6e6;')
        self.refresh_credits_btn.clicked.connect(self.refresh_credits)
        bottom_layout.addWidget(self.refresh_credits_btn)
        self.main_layout.addLayout(bottom_layout)

    def refresh_credits(self):
        import requests
        if not hasattr(self, 'token'):
            self.status_bar.showMessage('يجب تسجيل الدخول أولاً!', 4000)
            self.logs.append('[ERROR] يجب تسجيل الدخول أولاً عند تحديث الرصيد!')
            return
        headers = {'Authorization': f'Bearer {self.token}'}
        try:
            resp = requests.get('https://xiaomifrp.onrender.com/get_credits', headers=headers)
            data = resp.json()
            if resp.status_code == 200 and 'credits' in data:
                self.credits_label.setText(f"Available Credits | {data['credits']}")
                self.status_bar.showMessage('تم تحديث الرصيد بنجاح!', 3000)
            else:
                self.status_bar.showMessage('فشل تحديث الرصيد!', 4000)
                self.logs.append(f"[ERROR] تحديث الرصيد: {data.get('error', 'Unknown error')}")
        except Exception as e:
            self.status_bar.showMessage('فشل الاتصال بالسيرفر!', 4000)
            self.logs.append(f"[ERROR] تحديث الرصيد: {str(e)}")
    def create_operations_tab(self):
        tab = QWidget()
        main_layout = QVBoxLayout(tab)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        from PyQt5.QtWidgets import QTabWidget, QRadioButton
        sub_tabs = QTabWidget()
        sub_tabs.setStyleSheet('QTabBar::tab { background: #23242a; color: #00e6e6; font-weight: bold; min-width: 110px; min-height: 24px; } QTabBar::tab:selected { background: #18191d; color: #fff; }')

        # --- Reset Operations Tab ---
        reset_tab = QWidget()
        reset_layout = QVBoxLayout(reset_tab)
        reset_layout.setSpacing(12)
        reset_group = QGroupBox('Reset Operations')
        reset_group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        reset_form = QVBoxLayout(reset_group)

        self.op_radio_fastboot = QRadioButton('Fastboot to EDL')
        self.op_radio_mi_bypass = QRadioButton('Mi Account Bypass')
        self.op_radio_frp = QRadioButton('FRP Reset')
        self.op_radio_reset_efs = QRadioButton('Reset EFS')
        self.op_radio_backup_efs = QRadioButton('Backup EFS')
        self.op_radio_restore_efs = QRadioButton('Restore EFS')
        self.op_radio_fix_bootloop = QRadioButton('Fix Bootloop [ Fastboot ]')
        for r in [self.op_radio_fastboot, self.op_radio_mi_bypass, self.op_radio_frp, self.op_radio_reset_efs, self.op_radio_backup_efs, self.op_radio_restore_efs, self.op_radio_fix_bootloop]:
            r.setStyleSheet('color: #fff;')
        self.op_radio_fastboot.setChecked(True)
        row1 = QHBoxLayout(); row1.addWidget(self.op_radio_fastboot); row1.addWidget(self.op_radio_mi_bypass); row1.addWidget(self.op_radio_frp)
        row2 = QHBoxLayout(); row2.addWidget(self.op_radio_reset_efs); row2.addWidget(self.op_radio_backup_efs); row2.addWidget(self.op_radio_restore_efs)
        row3 = QHBoxLayout(); row3.addWidget(self.op_radio_fix_bootloop); row3.addStretch()
        reset_form.addLayout(row1)
        reset_form.addLayout(row2)
        reset_form.addLayout(row3)

        # Do Job button
        btn_row = QHBoxLayout()
        self.op_do_btn = QPushButton('  Do Job')
        self.op_do_btn.setStyleSheet('background: #23242a; color: #00e676; font-weight: bold; border-radius: 6px; padding: 6px 18px; border: 2px solid #00e676;')
        self.op_do_btn.setIcon(self.style().standardIcon(getattr(QStyle, 'SP_DialogApplyButton', 13)))
        self.op_do_btn.clicked.connect(self.op_do_job)
        btn_row.addStretch(); btn_row.addWidget(self.op_do_btn)
        reset_form.addLayout(btn_row)

        reset_layout.addWidget(reset_group)
        reset_layout.addStretch()
        sub_tabs.addTab(reset_tab, 'Reset Operations')

        # --- CPID Tab (placeholder) ---
        cpid_tab = QWidget()
        cpid_layout = QVBoxLayout(cpid_tab)
        cpid_layout.setContentsMargins(12, 12, 12, 12)
        cpid_label = QLabel('CPID Operations will be implemented here.')
        cpid_label.setStyleSheet('color: #b3b3b3; font-size: 15px;')
        cpid_layout.addWidget(cpid_label)
        cpid_layout.addStretch()
        sub_tabs.addTab(cpid_tab, 'CPID')

        main_layout.addWidget(sub_tabs)
        return tab

    def op_do_job(self):
        from PyQt5.QtCore import QTimer
        import requests
        # Determine selected operation
        if self.op_radio_fastboot.isChecked():
            op = 'fastboot_to_edl'; op_label = 'Fastboot to EDL'
        elif self.op_radio_mi_bypass.isChecked():
            op = 'mi_account_bypass'; op_label = 'Mi Account Bypass'
        elif self.op_radio_frp.isChecked():
            op = 'frp_reset'; op_label = 'FRP Reset'
        elif self.op_radio_reset_efs.isChecked():
            op = 'reset_efs'; op_label = 'Reset EFS'
        elif self.op_radio_backup_efs.isChecked():
            op = 'backup_efs'; op_label = 'Backup EFS'
        elif self.op_radio_restore_efs.isChecked():
            op = 'restore_efs'; op_label = 'Restore EFS'
        else:
            op = 'fix_bootloop'; op_label = 'Fix Bootloop [ Fastboot ]'
        # Animate progress
        self.progress.setValue(0)
        self.progress.setFormat('0 %')
        self.status_bar.showMessage(f'جاري تنفيذ العملية: {op_label} ...', 2000)
        def do_job():
            self.progress.setValue(50)
            self.progress.setFormat('50 %')
            # If not logged in, simulate
            if not hasattr(self, 'token'):
                self.logs.append(f'[ERROR] يجب تسجيل الدخول أولاً!')
                self.show_message('يجب تسجيل الدخول أولاً!\n(هذه محاكاة فقط، لم يتم الاتصال بالسيرفر)', error=True)
                self.status_bar.showMessage('يجب تسجيل الدخول أولاً!', 4000)
                self.progress.setValue(100)
                self.progress.setFormat('100 %')
                return
            headers = {'Authorization': f'Bearer {self.token}'}
            try:
                resp = requests.post('https://xiaomifrp.onrender.com/operation', json={'operation': op}, headers=headers)
                data = resp.json()
                if resp.status_code == 200:
                    self.logs.append(f"[SUCCESS] {op_label}: {data.get('message', 'تمت العملية بنجاح!')}")
                    self.show_message('تمت العملية بنجاح!', error=False)
                    self.status_bar.showMessage('تمت العملية بنجاح!', 4000)
                    credits = data.get('credits')
                    if credits is not None:
                        self.credits_label.setText(f"Available Credits | {credits}")
                else:
                    self.logs.append(f"[ERROR] {op_label}: {data.get('error', 'فشلت العملية!')}")
                    self.show_message('حدث خطأ أثناء تنفيذ العملية!', error=True)
                    self.status_bar.showMessage('حدث خطأ أثناء تنفيذ العملية!', 4000)
            except Exception as e:
                self.logs.append(f"[ERROR] {op_label}: {str(e)}")
                self.show_message('فشل الاتصال بالسيرفر!', error=True)
                self.status_bar.showMessage('فشل الاتصال بالسيرفر!', 4000)
            self.progress.setValue(100)
            self.progress.setFormat('100 %')
        QTimer.singleShot(800, do_job)
    def create_mi_assistant_tab(self):
        tab = QWidget()
        layout = QHBoxLayout(tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Left: Operations
        left_layout = QVBoxLayout()
        left_layout.setSpacing(12)
        group = QGroupBox('Mi Assistant Operations')
        group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        form = QVBoxLayout(group)

        from PyQt5.QtWidgets import QRadioButton
        self.mi_radio_read = QRadioButton('Read Device Information')
        self.mi_radio_frp = QRadioButton('Reset FRP')
        self.mi_radio_factory = QRadioButton('Reset Factory')
        self.mi_radio_read.setStyleSheet('color: #fff;')
        self.mi_radio_frp.setStyleSheet('color: #fff;')
        self.mi_radio_factory.setStyleSheet('color: #fff;')
        self.mi_radio_read.setChecked(True)
        form.addWidget(self.mi_radio_read)
        form.addWidget(self.mi_radio_frp)
        form.addWidget(self.mi_radio_factory)

        # Do Job button
        btn_row = QHBoxLayout()
        self.mi_do_btn = QPushButton('  Do Job')
        self.mi_do_btn.setStyleSheet('background: #23242a; color: #00e676; font-weight: bold; border-radius: 6px; padding: 6px 18px; border: 2px solid #00e676;')
        self.mi_do_btn.setIcon(self.style().standardIcon(getattr(QStyle, 'SP_DialogApplyButton', 13)))
        self.mi_do_btn.clicked.connect(self.mi_do_job)
        btn_row.addStretch()
        btn_row.addWidget(self.mi_do_btn)
        form.addLayout(btn_row)

        left_layout.addWidget(group)
        left_layout.addStretch()
        layout.addLayout(left_layout, 2)

        # Right: Logs (reuse main logs)
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        logs_group = QGroupBox('Logs')
        logs_group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        logs_layout = QVBoxLayout(logs_group)
        logs_layout.addWidget(self.logs)
        right_layout.addWidget(logs_group)
        layout.addLayout(right_layout, 3)
        return tab

    def mi_do_job(self):
        from PyQt5.QtCore import QTimer
        import requests
        # Determine selected operation
        if self.mi_radio_read.isChecked():
            op = 'read_info'
            op_label = 'قراءة معلومات الجهاز'
        elif self.mi_radio_frp.isChecked():
            op = 'reset_frp'
            op_label = 'إعادة ضبط FRP'
        else:
            op = 'reset_factory'
            op_label = 'إعادة ضبط المصنع'
        # Animate progress
        self.progress.setValue(0)
        self.progress.setFormat('0 %')
        self.status_bar.showMessage(f'جاري تنفيذ العملية: {op_label} ...', 2000)
        def do_job():
            self.progress.setValue(50)
            self.progress.setFormat('50 %')
            # If not logged in, simulate
            if not hasattr(self, 'token'):
                self.logs.append(f'[ERROR] يجب تسجيل الدخول أولاً!')
                self.show_message('يجب تسجيل الدخول أولاً!\n(هذه محاكاة فقط، لم يتم الاتصال بالسيرفر)', error=True)
                self.status_bar.showMessage('يجب تسجيل الدخول أولاً!', 4000)
                self.progress.setValue(100)
                self.progress.setFormat('100 %')
                return
            headers = {'Authorization': f'Bearer {self.token}'}
            try:
                resp = requests.post('http://127.0.0.1:5000/mi_assistant', json={'operation': op}, headers=headers)
                data = resp.json()
                if resp.status_code == 200:
                    self.logs.append(f"[SUCCESS] {op_label}: {data.get('message', 'تمت العملية بنجاح!')}")
                    self.show_message('تمت العملية بنجاح!', error=False)
                    self.status_bar.showMessage('تمت العملية بنجاح!', 4000)
                    credits = data.get('credits')
                    if credits is not None:
                        self.credits_label.setText(f"Available Credits | {credits}")
                else:
                    self.logs.append(f"[ERROR] {op_label}: {data.get('error', 'فشلت العملية!')}")
                    self.show_message('حدث خطأ أثناء تنفيذ العملية!', error=True)
                    self.status_bar.showMessage('حدث خطأ أثناء تنفيذ العملية!', 4000)
            except Exception as e:
                self.logs.append(f"[ERROR] {op_label}: {str(e)}")
                self.show_message('فشل الاتصال بالسيرفر!', error=True)
                self.status_bar.showMessage('فشل الاتصال بالسيرفر!', 4000)
            self.progress.setValue(100)
            self.progress.setFormat('100 %')
        QTimer.singleShot(800, do_job)
    def create_oplus_login_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        group = QGroupBox('Oplus Login')
        group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        form = QVBoxLayout()

        from PyQt5.QtWidgets import QRadioButton
        self.oplus_radio_realme_loader = QRadioButton('Realme Loader Login [ Oplus Flash Tool v5.9.11 ]')
        self.oplus_radio_realme_msm = QRadioButton('Realme Loader Login [ MSM Download Tool v2.0.71 ]')
        self.oplus_radio_oneplus_loader = QRadioButton('Oneplus Loader Login [ Oplus Flash Tool v5.6.44 ]')
        self.oplus_radio_oneplus_msm = QRadioButton('Oneplus Loader Login [ MSM Download Tool v2.0.72 ]')
        for r in [self.oplus_radio_realme_loader, self.oplus_radio_realme_msm, self.oplus_radio_oneplus_loader, self.oplus_radio_oneplus_msm]:
            r.setStyleSheet('color: #fff;')
        self.oplus_radio_realme_loader.setChecked(True)
        form.addWidget(self.oplus_radio_realme_loader)
        form.addWidget(self.oplus_radio_realme_msm)
        form.addWidget(self.oplus_radio_oneplus_loader)
        form.addWidget(self.oplus_radio_oneplus_msm)

        # Do Job button
        btn_row = QHBoxLayout()
        self.oplus_do_btn = QPushButton('  Do Job')
        self.oplus_do_btn.setStyleSheet('background: #23242a; color: #00e676; font-weight: bold; border-radius: 6px; padding: 6px 18px; border: 2px solid #00e676;')
        self.oplus_do_btn.setIcon(self.style().standardIcon(getattr(QStyle, 'SP_DialogApplyButton', 13)))
        self.oplus_do_btn.clicked.connect(self.oplus_do_job)
        btn_row.addStretch(); btn_row.addWidget(self.oplus_do_btn)
        form.addLayout(btn_row)

        group.setLayout(form)
        layout.addWidget(group)
        tab.setLayout(layout)
        return tab

    def oplus_do_job(self):
        from PyQt5.QtCore import QTimer
        import requests
        # Determine selected operation
        if self.oplus_radio_realme_loader.isChecked():
            op = 'realme_loader_flash'; op_label = 'Realme Loader Login [Oplus Flash Tool v5.9.11]'
        elif self.oplus_radio_realme_msm.isChecked():
            op = 'realme_loader_msm'; op_label = 'Realme Loader Login [MSM Download Tool v2.0.71]'
        elif self.oplus_radio_oneplus_loader.isChecked():
            op = 'oneplus_loader_flash'; op_label = 'Oneplus Loader Login [Oplus Flash Tool v5.6.44]'
        else:
            op = 'oneplus_loader_msm'; op_label = 'Oneplus Loader Login [MSM Download Tool v2.0.72]'
        # Animate progress
        self.progress.setValue(0)
        self.progress.setFormat('0 %')
        self.status_bar.showMessage(f'جاري تنفيذ العملية: {op_label} ...', 2000)
        def do_job():
            self.progress.setValue(50)
            self.progress.setFormat('50 %')
            # If not logged in, simulate
            if not hasattr(self, 'token'):
                self.logs.append(f'[ERROR] يجب تسجيل الدخول أولاً!')
                self.show_message('يجب تسجيل الدخول أولاً!\n(هذه محاكاة فقط، لم يتم الاتصال بالسيرفر)', error=True)
                self.status_bar.showMessage('يجب تسجيل الدخول أولاً!', 4000)
                self.progress.setValue(100)
                self.progress.setFormat('100 %')
                return
            headers = {'Authorization': f'Bearer {self.token}'}
            try:
                resp = requests.post('http://127.0.0.1:5000/oplus_login', json={'operation': op}, headers=headers)
                data = resp.json()
                if resp.status_code == 200:
                    self.logs.append(f"[SUCCESS] {op_label}: {data.get('message', 'تمت العملية بنجاح!')}")
                    self.show_message('تمت العملية بنجاح!', error=False)
                    self.status_bar.showMessage('تمت العملية بنجاح!', 4000)
                    credits = data.get('credits')
                    if credits is not None:
                        self.credits_label.setText(f"Available Credits | {credits}")
                else:
                    self.logs.append(f"[ERROR] {op_label}: {data.get('error', 'فشلت العملية!')}")
                    self.show_message('حدث خطأ أثناء تنفيذ العملية!', error=True)
                    self.status_bar.showMessage('حدث خطأ أثناء تنفيذ العملية!', 4000)
            except Exception as e:
                self.logs.append(f"[ERROR] {op_label}: {str(e)}")
                self.show_message('فشل الاتصال بالسيرفر!', error=True)
                self.status_bar.showMessage('فشل الاتصال بالسيرفر!', 4000)
            self.progress.setValue(100)
            self.progress.setFormat('100 %')
        QTimer.singleShot(800, do_job)
    def create_register_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        group = QGroupBox('Register User')
        group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        form = QVBoxLayout(group)

        # Username
        user_row = QHBoxLayout()
        user_label = QLabel('UserName')
        user_label.setMinimumWidth(80)
        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText('Enter your username')
        self.reg_username.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        user_row.addWidget(user_label)
        user_row.addWidget(self.reg_username)
        form.addLayout(user_row)

        # Email
        email_row = QHBoxLayout()
        email_label = QLabel('Email')
        email_label.setMinimumWidth(80)
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText('Enter your email')
        self.reg_email.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        email_row.addWidget(email_label)
        email_row.addWidget(self.reg_email)
        form.addLayout(email_row)

        # Password
        pass_row = QHBoxLayout()
        pass_label = QLabel('Password')
        pass_label.setMinimumWidth(80)
        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText('Enter your password')
        self.reg_password.setEchoMode(QLineEdit.Password)
        self.reg_password.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        pass_row.addWidget(pass_label)
        pass_row.addWidget(self.reg_password)
        form.addLayout(pass_row)

        # Register button
        btn_row = QHBoxLayout()
        self.register_btn = QPushButton('  Register')
        self.register_btn.setStyleSheet('background: #23242a; color: #00e676; font-weight: bold; border-radius: 6px; padding: 6px 18px; border: 2px solid #00e676;')
        self.register_btn.setIcon(self.style().standardIcon(getattr(QStyle, 'SP_DialogApplyButton', 13)))
        self.register_btn.clicked.connect(self.register_action)
        btn_row.addStretch()
        btn_row.addWidget(self.register_btn)
        form.addLayout(btn_row)

        # Status label
        self.reg_status = QLabel()
        self.reg_status.setStyleSheet('color: #ff6666; font-size: 15px;')
        form.addWidget(self.reg_status)

        layout.addWidget(group)
        layout.addStretch()
        return tab
        self.tabs.addTab(QWidget(), 'Server Status')
    def create_login_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        group = QGroupBox('Login User')
        group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        form = QVBoxLayout(group)

        # Email
        email_row = QHBoxLayout()
        email_label = QLabel('Email')
        email_label.setMinimumWidth(80)
        self.login_email = QLineEdit()
        self.login_email.setPlaceholderText('Enter your email')
        self.login_email.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        email_row.addWidget(email_label)
        email_row.addWidget(self.login_email)
        form.addLayout(email_row)

        # Password
        pass_row = QHBoxLayout()
        pass_label = QLabel('Password')
        pass_label.setMinimumWidth(80)
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText('Enter your password')
        self.login_password.setEchoMode(QLineEdit.Password)
        self.login_password.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        # Show/hide password button
        self.show_pass_btn = QPushButton()
        self.show_pass_btn.setCheckable(True)
        self.show_pass_btn.setFixedWidth(32)
        self.show_pass_btn.setStyleSheet('background: #23242a; color: #fff; border: none;')
        self.show_pass_btn.setText('👁')
        self.show_pass_btn.clicked.connect(self.toggle_password_visibility)
        pass_row.addWidget(pass_label)
        pass_row.addWidget(self.login_password)
        pass_row.addWidget(self.show_pass_btn)
        form.addLayout(pass_row)

        # Remember me
        remember_row = QHBoxLayout()
        self.remember_me = QCheckBox('Remember me')
        self.remember_me.setStyleSheet('color: #fff;')
        remember_row.addWidget(self.remember_me)
        remember_row.addStretch()
        form.addLayout(remember_row)

        # Login button
        btn_row = QHBoxLayout()
        self.login_btn = QPushButton('  Login')
        self.login_btn.setStyleSheet('background: #23242a; color: #00e676; font-weight: bold; border-radius: 6px; padding: 6px 18px; border: 2px solid #00e676;')
        self.login_btn.setIcon(self.style().standardIcon(getattr(QStyle, 'SP_DialogApplyButton', 13)))
        self.login_btn.clicked.connect(self.login_action)
        btn_row.addStretch()
        btn_row.addWidget(self.login_btn)
        form.addLayout(btn_row)

        # Status label
        self.login_status = QLabel()
        self.login_status.setStyleSheet('color: #ff6666; font-size: 15px;')
        form.addWidget(self.login_status)

        layout.addWidget(group)
        layout.addStretch()
        return tab

    def toggle_password_visibility(self):
        if self.show_pass_btn.isChecked():
            self.login_password.setEchoMode(QLineEdit.Normal)
        else:
            self.login_password.setEchoMode(QLineEdit.Password)

    def login_action(self):
        import requests
        email = self.login_email.text().strip()
        password = self.login_password.text().strip()
        if not email or not password:
            self.login_status.setText('يرجى إدخال البريد وكلمة المرور')
            self.status_bar.showMessage('يرجى إدخال البريد وكلمة المرور', 4000)
            return
        self.login_status.setText('جاري تسجيل الدخول ...')
        self.status_bar.showMessage('جاري تسجيل الدخول ...', 2000)
        try:
            resp = requests.post('http://127.0.0.1:5000/login', json={'email': email, 'password': password})
            data = resp.json()
            if resp.status_code == 200 and 'token' in data:
                self.token = data['token']
                credits = data.get('credits', 5)
                self.credits_label.setText(f"Available Credits | {credits}")
                self.login_status.setStyleSheet('color: #00e6e6; font-size: 15px;')
                self.login_status.setText('تم تسجيل الدخول بنجاح!')
                self.status_bar.showMessage('تم تسجيل الدخول بنجاح!', 4000)
                self.logs.append(f"[LOGIN] {email} -> OK")
            else:
                self.login_status.setStyleSheet('color: #ff6666; font-size: 15px;')
                self.login_status.setText(data.get('error', 'فشل تسجيل الدخول!'))
                self.status_bar.showMessage('فشل تسجيل الدخول!', 4000)
                self.logs.append(f"[LOGIN ERROR] {data.get('error', 'Login failed')}")
        except Exception as e:
            self.login_status.setStyleSheet('color: #ff6666; font-size: 15px;')
            self.login_status.setText('فشل الاتصال بالسيرفر!')
            self.status_bar.showMessage('فشل الاتصال بالسيرفر!', 4000)
            self.logs.append(f"[LOGIN ERROR] {str(e)}")

    def create_flash_tab(self):
        tab = QWidget()
        main_hbox = QHBoxLayout(tab)
        main_hbox.setContentsMargins(0, 0, 0, 0)
        main_hbox.setSpacing(8)

        # Left: Settings & Table
        left_layout = QVBoxLayout()
        left_layout.setSpacing(8)
        # Settings
        settings_group = QGroupBox('Setting')
        settings_group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        settings_layout = QHBoxLayout(settings_group)
        self.combobox = QComboBox()
        self.combobox.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        self.combobox.addItem('')
        self.combobox.setMinimumWidth(200)
        self.auto_checkbox = QCheckBox('Auto')
        self.auto_checkbox.setStyleSheet('color: #fff;')
        self.model_input = QLineEdit()
        self.model_input.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        self.model_input.setPlaceholderText('Model')
        settings_layout.addWidget(QLabel('ComPort'))
        settings_layout.addWidget(self.combobox)
        settings_layout.addWidget(self.auto_checkbox)
        settings_layout.addWidget(QLabel('Model'))
        settings_layout.addWidget(self.model_input)
        left_layout.addWidget(settings_group)
        # Table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(['Partition Name', 'Start Address', 'Size', 'File Name'])
        self.table.setStyleSheet('QTableWidget { background: #18191d; color: #fff; border: 1px solid #333; font-size: 15px; } QHeaderView::section { background: #23242a; color: #00e6e6; font-weight: bold; font-size: 15px; }')
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        left_layout.addWidget(self.table)
        # Options
        options_group = QGroupBox('Options')
        options_group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        options_layout = QHBoxLayout(options_group)
        self.firmware_input = QLineEdit()
        self.firmware_input.setStyleSheet('background: #23242a; color: #fff; border: 1px solid #444;')
        self.firmware_btn = QPushButton()
        self.firmware_btn.setText('📁')
        self.firmware_btn.setStyleSheet('background: #23242a; color: #fff; border: none;')
        self.firmware_btn.setFixedWidth(32)
        self.firmware_btn.clicked.connect(self.select_firmware_file)
        options_layout.addWidget(QLabel('Firmware'))
        options_layout.addWidget(self.firmware_input)
        options_layout.addWidget(self.firmware_btn)
        self.select_all = QCheckBox('Select All')
        self.select_all.setChecked(True)
        self.select_all.setStyleSheet('color: #fff;')
        self.reboot = QCheckBox('Reboot')
        self.reboot.setChecked(True)
        self.reboot.setStyleSheet('color: #fff;')
        self.reset_frp = QCheckBox('Reset FRP')
        self.reset_frp.setChecked(True)
        self.reset_frp.setStyleSheet('color: #fff;')
        options_layout.addWidget(self.select_all)
        options_layout.addWidget(self.reboot)
        options_layout.addWidget(self.reset_frp)
        self.flash_btn = QPushButton(' Flash')
        self.flash_btn.setStyleSheet('background: #23242a; color: #00e676; font-weight: bold; border-radius: 6px; padding: 6px 18px; border: 2px solid #00e676;')
        self.flash_btn.setIcon(self.style().standardIcon(getattr(QStyle, 'SP_DialogApplyButton', 13)))
        self.flash_btn.clicked.connect(self.flash_action)
        options_layout.addWidget(self.flash_btn)
        left_layout.addWidget(options_group)
        main_hbox.addLayout(left_layout, 2)

        # Right: Logs
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        logs_group = QGroupBox('Logs')
        logs_group.setStyleSheet('QGroupBox { color: #00e6e6; font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 8px; }')
        logs_layout = QVBoxLayout(logs_group)
        self.logs = QTextEdit()
        self.logs.setReadOnly(True)
        self.logs.setStyleSheet('background: #18191d; color: #00e6e6; font-size: 15px; border-radius: 6px;')
        self.logs.setHtml('<span style="color:#00e6e6;">Logging in <span style="color:#00ff99;">test@gmail.com</span> ... <span style="color:#00ff99;">Ok</span><br>Getting Supported Models...<span style="color:#00ff99;">Ok</span><br><br><span style="color:#00e6e6; font-size:18px;">SERVER STATUS</span><br><br>'
            'QUALCOMM FIRMWARE FLASH ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'MEDIATEK FIRMWARE FLASH ... <span style="color:#0099ff;">[1 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'FASTBOOT TO EDL ... <span style="color:#0099ff;">[1 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'MI ASSISTANT FRP ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'REALME LOGIN ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span><br>'
            'ONEPLUS LOGIN ... <span style="color:#0099ff;">[3 credits]</span> ... <span style="color:#00ff99;">ONLINE</span>'
        )
        logs_layout.addWidget(self.logs)
        right_layout.addWidget(logs_group)
        main_hbox.addLayout(right_layout, 1)
        return tab


    def register_action(self):
        import requests
        username = self.reg_username.text().strip()
        email = self.reg_email.text().strip()
        password = self.reg_password.text().strip()
        if not username or not email or not password:
            self.reg_status.setText('يرجى إدخال اسم المستخدم والبريد وكلمة المرور')
            self.status_bar.showMessage('يرجى إدخال جميع الحقول', 4000)
            return
        self.reg_status.setText('جاري التسجيل ...')
        self.status_bar.showMessage('جاري التسجيل ...', 2000)
        try:
            resp = requests.post('http://127.0.0.1:5000/register', json={'username': username, 'email': email, 'password': password})
            data = resp.json()
            if resp.status_code == 200:
                self.reg_status.setStyleSheet('color: #00e6e6; font-size: 15px;')
                self.reg_status.setText(data.get('message', 'تم التسجيل بنجاح!'))
                self.status_bar.showMessage('تم التسجيل بنجاح!', 4000)
                self.logs.append(f"[REGISTER] {email} -> OK")
            else:
                self.reg_status.setStyleSheet('color: #ff6666; font-size: 15px;')
                self.reg_status.setText(data.get('error', 'فشل التسجيل!'))
                self.status_bar.showMessage('فشل التسجيل!', 4000)
                self.logs.append(f"[REGISTER ERROR] {data.get('error', 'Register failed')}")
        except Exception as e:
            self.reg_status.setStyleSheet('color: #ff6666; font-size: 15px;')
            self.reg_status.setText('فشل الاتصال بالسيرفر!')
            self.status_bar.showMessage('فشل الاتصال بالسيرفر!', 4000)
            self.logs.append(f"[REGISTER ERROR] {str(e)}")

    # ...existing code...
    def flash_action(self):
        from PyQt5.QtCore import QTimer
        import requests
        model = self.model_input.text().strip()
        firmware = self.firmware_input.text().strip()
        # Always animate progress for user feedback
        self.progress.setValue(0)
        self.progress.setFormat('0 %')
        self.status_bar.showMessage('جاري التفليش ...', 2000)
        def do_flash():
            self.progress.setValue(50)
            self.progress.setFormat('50 %')
            # If not logged in, show feedback and simulate a flash
            if not hasattr(self, 'token'):
                self.logs.append('[ERROR] يجب تسجيل الدخول أولاً!')
                self.show_message('يجب تسجيل الدخول أولاً!\n(هذه محاكاة فقط، لم يتم الاتصال بالسيرفر)', error=True)
                self.status_bar.showMessage('يجب تسجيل الدخول أولاً!', 4000)
                self.progress.setValue(100)
                self.progress.setFormat('100 %')
                return
            headers = {'Authorization': f'Bearer {self.token}'}
            payload = {'model': model, 'firmware': firmware}
            try:
                resp = requests.post('http://127.0.0.1:5000/flash', json=payload, headers=headers)
                data = resp.json()
                if resp.status_code == 200:
                    credits = data.get('credits')
                    if credits is not None:
                        self.credits_label.setText(f"Available Credits | {credits}")
                    self.logs.append(f"[SUCCESS] {data.get('message', 'Flashing done!')}")
                    self.show_message('تمت العملية بنجاح!', error=False)
                    self.status_bar.showMessage('تمت العملية بنجاح!', 4000)
                else:
                    self.logs.append(f"[ERROR] {data.get('error', 'Flash failed')}")
                    self.show_message('حدث خطأ أثناء التفليش!', error=True)
                    self.status_bar.showMessage('حدث خطأ أثناء التفليش!', 4000)
            except Exception as e:
                self.logs.append(f"[ERROR] {str(e)}")
                self.show_message('فشل الاتصال بالسيرفر!', error=True)
                self.status_bar.showMessage('فشل الاتصال بالسيرفر!', 4000)
            self.progress.setValue(100)
            self.progress.setFormat('100 %')
        QTimer.singleShot(800, do_flash)

    def select_firmware_file(self):
        file, _ = QFileDialog.getOpenFileName(self, 'اختر ملف الفيرموير', '', 'All Files (*.*)')
        if file:
            self.firmware_input.setText(file)
            self.status_bar.showMessage('تم اختيار ملف الفيرموير', 3000)

    def show_message(self, msg, error=False):
        mbox = QMessageBox(self)
        mbox.setWindowTitle('نتيجة العملية')
        mbox.setText(msg)
        mbox.setIcon(QMessageBox.Critical if error else QMessageBox.Information)
        mbox.setStandardButtons(QMessageBox.Ok)
        mbox.exec_()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = HanoverToolUI()
    win.show()
    sys.exit(app.exec_())
