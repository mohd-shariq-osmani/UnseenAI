import sys
import keyboard
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
    QTextEdit, QLineEdit, QSystemTrayIcon, QMenu, QComboBox, QLabel,
    QPushButton, QDialog, QFormLayout, QDialogButtonBox, QCheckBox
)
from PySide6.QtCore import Qt, Signal, QObject, QSettings
from PySide6.QtGui import QIcon, QAction
from ai_providers import LMStudioProvider, OpenRouterProvider, ProviderWorker
from context_utils import get_clipboard_text, get_screen_base64
from audio_worker import AudioTranscriber

class ShortcutHandler(QObject):
    toggle_signal = Signal()

    def __init__(self):
        super().__init__()
        keyboard.add_hotkey('ctrl+space', self.emit_toggle)

    def emit_toggle(self):
        self.toggle_signal.emit()

class SettingsDialog(QDialog):
    def __init__(self, openrouter_provider, parent=None):
        super().__init__(parent)
        self.openrouter_provider = openrouter_provider
        self.setWindowTitle("Settings")
        self.setMinimumWidth(400)
        
        layout = QFormLayout(self)
        
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        existing_key = self.openrouter_provider.get_api_key()
        if existing_key:
            self.api_key_input.setText(existing_key)
            
        layout.addRow("OpenRouter API Key:", self.api_key_input)
        
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.save_settings)
        button_box.rejected.connect(self.reject)
        
        layout.addRow(button_box)

    def save_settings(self):
        new_key = self.api_key_input.text().strip()
        self.openrouter_provider.set_api_key(new_key)
        self.accept()

class UnseenAIWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.settings = QSettings("UnseenAI", "UnseenAI_Config")
        
        self.providers = {
            "LM Studio (Local)": LMStudioProvider(),
            "OpenRouter (Cloud)": OpenRouterProvider()
        }
        
        saved_provider = self.settings.value("active_provider", "LM Studio (Local)")
        if saved_provider not in self.providers:
            saved_provider = "LM Studio (Local)"
            
        self.active_provider = self.providers[saved_provider]
        
        self.messages = []
        self.current_worker = None
        
        # Meeting context
        self.audio_worker = None
        self.meeting_transcript = ""
        
        self.initUI()
        self.setup_tray()
        
        self.shortcut_handler = ShortcutHandler()
        self.shortcut_handler.toggle_signal.connect(self.toggle_visibility)
        
        # Select the saved provider in UI
        self.provider_combo.setCurrentText(saved_provider)
        
        # Models are loaded inside on_provider_changed triggered by setCurrentText if it changed, 
        # or we manually call it
        self.load_models()

    def initUI(self):
        self.setWindowTitle('UnseenAI')
        self.resize(650, 500)
        
        # Borderless, floating, always on top
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Phase 5: Make window invisible to screen capture (Windows only)
        if sys.platform == "win32":
            import ctypes
            try:
                # WDA_EXCLUDEFROMCAPTURE = 0x00000011
                ctypes.windll.user32.SetWindowDisplayAffinity(int(self.winId()), 0x00000011)
            except Exception as e:
                print(f"Failed to set window display affinity: {e}")

        central_widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Top Bar (Provider / Model selection)
        top_bar = QHBoxLayout()
        
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(list(self.providers.keys()))
        self.provider_combo.setStyleSheet("background-color: #3b3b3b; color: white; border: 1px solid #555; padding: 2px;")
        self.provider_combo.currentTextChanged.connect(self.on_provider_changed)
        top_bar.addWidget(self.provider_combo)
        
        self.status_label = QLabel("● CONNECTED")
        self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        top_bar.addWidget(self.status_label)
        
        top_bar.addStretch()
        
        self.model_combo = QComboBox()
        self.model_combo.setStyleSheet("background-color: #3b3b3b; color: white; border: 1px solid #555; padding: 2px;")
        self.model_combo.currentTextChanged.connect(self.on_model_changed)
        top_bar.addWidget(self.model_combo)
        
        self.settings_btn = QPushButton("⚙️")
        self.settings_btn.setStyleSheet("background-color: transparent; border: none; font-size: 16px;")
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.clicked.connect(self.open_settings)
        top_bar.addWidget(self.settings_btn)
        
        layout.addLayout(top_bar)
        
        # Chat history display
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("background-color: #2b2b2b; color: #ffffff; border: 1px solid #444; border-radius: 5px; padding: 5px;")
        layout.addWidget(self.chat_display)
        
        # Bottom Bar for Input and Context Toggles
        bottom_layout = QHBoxLayout()
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask anything...")
        self.input_field.setStyleSheet("background-color: #3b3b3b; color: #ffffff; border: 1px solid #555; border-radius: 5px; padding: 8px;")
        self.input_field.returnPressed.connect(self.handle_input)
        bottom_layout.addWidget(self.input_field, stretch=1)
        
        self.cb_screen = QCheckBox("🖥️ Screen")
        self.cb_screen.setStyleSheet("color: white;")
        bottom_layout.addWidget(self.cb_screen)
        
        self.cb_clipboard = QCheckBox("📋 Clipboard")
        self.cb_clipboard.setStyleSheet("color: white;")
        bottom_layout.addWidget(self.cb_clipboard)
        
        self.cb_meeting = QCheckBox("🎙️ Meeting")
        self.cb_meeting.setStyleSheet("color: white;")
        self.cb_meeting.stateChanged.connect(self.on_meeting_toggled)
        bottom_layout.addWidget(self.cb_meeting)
        
        self.cb_auto_reply_sys = QCheckBox("🔄 Reply to Interviewer")
        self.cb_auto_reply_sys.setStyleSheet("color: white;")
        bottom_layout.addWidget(self.cb_auto_reply_sys)
        
        self.cb_auto_reply_mic = QCheckBox("🔄 Reply to You")
        self.cb_auto_reply_mic.setStyleSheet("color: white;")
        bottom_layout.addWidget(self.cb_auto_reply_mic)
        
        layout.addLayout(bottom_layout)
        
        from PySide6.QtWidgets import QSizeGrip
        size_grip = QSizeGrip(self)
        layout.addWidget(size_grip, 0, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight)
        
        central_widget.setLayout(layout)
        central_widget.setStyleSheet("background-color: #1e1e1e; border-radius: 10px; border: 1px solid #333;")
        self.setCentralWidget(central_widget)
        
        self.center_window()

    def on_provider_changed(self, text):
        self.active_provider = self.providers[text]
        self.settings.setValue("active_provider", text)
        self.load_models()

    def on_model_changed(self, text):
        if text:
            self.settings.setValue("active_model", text)

    def on_meeting_toggled(self, state):
        if state == Qt.CheckState.Checked.value:
            self.meeting_transcript = ""
            self.audio_worker = AudioTranscriber()
            self.audio_worker.transcription_received.connect(self.on_transcription_received)
            self.audio_worker.start()
            self.chat_display.append("<span style='color: #FFC107;'><i>[Meeting recording & transcription started]</i></span><br>")
        else:
            if self.audio_worker:
                self.audio_worker.stop()
                self.audio_worker = None
            self.chat_display.append("<span style='color: #FFC107;'><i>[Meeting recording stopped]</i></span><br>")

    def on_transcription_received(self, text, source):
        prefix = "Mic" if source == "mic" else "System"
        formatted_text = f"[{prefix}]: {text}"
        self.meeting_transcript += f" {formatted_text}"
        
        # Display in real-time
        self.chat_display.append(f"<span style='color: #FF9800;'><i>{formatted_text}</i></span><br>")
        
        # Scroll to bottom
        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.chat_display.setTextCursor(cursor)
        
        auto_sys = self.cb_auto_reply_sys.isChecked() and source == "system"
        auto_mic = self.cb_auto_reply_mic.isChecked() and source == "mic"
        
        if auto_sys or auto_mic:
            # Auto reply based on the selected audio source
            self.input_field.setText(text)
            self.handle_input()

    def load_models(self):
        self.model_combo.blockSignals(True)
        self.model_combo.clear()
        
        if isinstance(self.active_provider, OpenRouterProvider) and not self.active_provider.get_api_key():
            self.model_combo.addItem("API Key Missing")
            self.status_label.setText("○ OFFLINE")
            self.status_label.setStyleSheet("color: #F44336; font-weight: bold;")
            self.model_combo.blockSignals(False)
            return

        models = self.active_provider.get_models()
        if models:
            self.model_combo.addItems(models)
            self.status_label.setText("● CONNECTED")
            self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            
            # Restore saved model if present
            saved_model = self.settings.value("active_model", "")
            if saved_model in models:
                self.model_combo.setCurrentText(saved_model)
        else:
            self.model_combo.addItem("No models found")
            self.status_label.setText("○ OFFLINE")
            self.status_label.setStyleSheet("color: #F44336; font-weight: bold;")
            
        self.model_combo.blockSignals(False)

    def open_settings(self):
        dialog = SettingsDialog(self.providers["OpenRouter (Cloud)"], self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_models()

    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        size = self.geometry()
        self.move(
            (screen.width() - size.width()) // 2,
            (screen.height() - size.height()) // 2
        )

    def handle_input(self):
        # Prevent PySide6 hard crash caused by overwriting a running QThread
        if self.current_worker and self.current_worker.isRunning():
            return
            
        text = self.input_field.text().strip()
        if not text:
            return
            
        model = self.model_combo.currentText()
        if model in ("No models found", "API Key Missing"):
            self.chat_display.append("<span style='color: #F44336;'>Error: Provider not configured correctly.</span><br>")
            return

        user_content = [{"type": "text", "text": text}]

        if self.cb_clipboard.isChecked():
            clip_text = get_clipboard_text()
            if clip_text:
                user_content.append({"type": "text", "text": f"\n\n[Clipboard Content]:\n{clip_text}"})
        
        if self.cb_screen.isChecked():
            img_b64 = get_screen_base64()
            if img_b64:
                user_content.append({
                    "type": "image_url",
                    "image_url": {"url": img_b64}
                })
                
        if self.cb_meeting.isChecked() and self.meeting_transcript.strip():
            user_content.append({"type": "text", "text": f"\n\n[Meeting Audio Transcript]:\n{self.meeting_transcript.strip()}"})
            # Clear it so we don't send duplicate old context forever
            self.meeting_transcript = ""

        # Display cleanly in UI
        context_tags = []
        if self.cb_screen.isChecked(): context_tags.append("[Screen Attached]")
        if self.cb_clipboard.isChecked(): context_tags.append("[Clipboard Attached]")
        if self.cb_meeting.isChecked(): context_tags.append("[Audio Attached]")
        
        display_text = text
        if context_tags:
            display_text += f" <span style='color: #999; font-size: 10px;'>{' '.join(context_tags)}</span>"
            
        self.chat_display.append(f"<span style='color: #64B5F6;'><b>You:</b></span> {display_text}<br>")
        self.input_field.clear()
        
        # Reset simple checkboxes (leave meeting checked to keep transcribing)
        self.cb_screen.setChecked(False)
        self.cb_clipboard.setChecked(False)

        if len(user_content) == 1 and user_content[0]["type"] == "text":
            final_content = user_content[0]["text"]
        else:
            final_content = user_content

        self.messages.append({"role": "user", "content": final_content})
        
        # Prepare for AI response
        self.chat_display.append("<span style='color: #81C784;'><b>AI:</b></span> ")
        
        self.current_worker = ProviderWorker(
            self.active_provider, 
            model, 
            self.messages, 
            system_prompt=(
                "You are an elite interview copilot assistant. "
                "Your ONLY goal is to provide extremely short, punchy, and direct answers to help the user during a live technical interview. "
                "Provide the answer in 1-2 sentences maximum, or a very brief bulleted list/code snippet. "
                "DO NOT write paragraphs. DO NOT be conversational. Give just the core logic or exact answer required."
            )
        )
        self.current_worker.chunk_received.connect(self.on_chunk_received)
        self.current_worker.finished.connect(self.on_generation_finished)
        self.current_worker.error.connect(self.on_generation_error)
        
        self.current_response = ""
        self.current_worker.start()

    def on_chunk_received(self, chunk):
        self.current_response += chunk
        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.insertText(chunk)
        self.chat_display.setTextCursor(cursor)
        
    def on_generation_finished(self):
        self.messages.append({"role": "assistant", "content": self.current_response})
        self.chat_display.append("<br><br>")
        if self.current_worker:
            self.current_worker.deleteLater()
            self.current_worker = None

    def on_generation_error(self, error_msg):
        self.chat_display.append(f"<br><span style='color: #F44336;'>Error: {error_msg}</span><br><br>")
        if self.current_worker:
            self.current_worker.deleteLater()
            self.current_worker = None

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.activateWindow()
            self.input_field.setFocus()

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        icon = QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_ComputerIcon)
        self.tray_icon.setIcon(icon)
        
        tray_menu = QMenu()
        
        show_action = QAction("Open UnseenAI", self)
        show_action.triggered.connect(self.show_app)
        tray_menu.addAction(show_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def show_app(self):
        self.show()
        self.activateWindow()

if __name__ == '__main__':
    import multiprocessing as mp
    mp.freeze_support()
    
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    window = UnseenAIWindow()
    window.show()
    
    sys.exit(app.exec())
