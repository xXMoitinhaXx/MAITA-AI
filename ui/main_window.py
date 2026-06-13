from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QPushButton, QFrame, QSplitter,
    QSizePolicy, QMessageBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon

from agent.agent import Agent
from ui.chat_widget import ChatWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.agent = Agent()
        self._setup_window()
        self._setup_ui()
        self._load_models()

    def _setup_window(self):
        self.setWindowTitle("Ollama Desktop Agent")
        self.setMinimumSize(900, 650)
        self.resize(1100, 720)
        self.setStyleSheet("""
            QMainWindow { background: #F3F4F6; }
            QSplitter::handle { background: #E5E7EB; width: 1px; }
        """)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ───────────────────────────────────────────────────────────
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("""
            QFrame {
                background: #1E1B2E;
                border: none;
            }
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 20, 16, 20)
        sidebar_layout.setSpacing(16)

        # Logo / title
        title_label = QLabel("🤖 Ollama Agent")
        title_label.setFont(QFont("Inter", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #F3E8FF; padding: 4px 0;")
        sidebar_layout.addWidget(title_label)

        sep1 = self._make_separator()
        sidebar_layout.addWidget(sep1)

        # Model selector
        model_label = QLabel("Model")
        model_label.setFont(QFont("Inter", 10, QFont.Weight.Medium))
        model_label.setStyleSheet("color: #9CA3AF; letter-spacing: 0.5px;")
        sidebar_layout.addWidget(model_label)

        self.model_combo = QComboBox()
        self.model_combo.setFont(QFont("Inter", 11))
        self.model_combo.setStyleSheet("""
            QComboBox {
                background: #2D2B3D;
                color: #F9FAFB;
                border: 1.5px solid #4C1D95;
                border-radius: 6px;
                padding: 8px 10px;
            }
            QComboBox:hover { border-color: #7C3AED; }
            QComboBox::drop-down { border: none; width: 24px; }
            QComboBox QAbstractItemView {
                background: #2D2B3D;
                color: #F9FAFB;
                selection-background-color: #4C1D95;
                border: 1px solid #4C1D95;
            }
        """)
        self.model_combo.currentTextChanged.connect(self._on_model_changed)
        sidebar_layout.addWidget(self.model_combo)

        # Refresh models
        refresh_btn = QPushButton("↻  Refresh models")
        refresh_btn.setFont(QFont("Inter", 10))
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #A78BFA;
                border: 1px solid #4C1D95;
                border-radius: 6px;
                padding: 6px 10px;
                text-align: left;
            }
            QPushButton:hover { background: #2D2B3D; }
        """)
        refresh_btn.clicked.connect(self._load_models)
        sidebar_layout.addWidget(refresh_btn)

        sep2 = self._make_separator()
        sidebar_layout.addWidget(sep2)

        # New chat button
        new_chat_btn = QPushButton("＋  New conversation")
        new_chat_btn.setFont(QFont("Inter", 11, QFont.Weight.Medium))
        new_chat_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_chat_btn.setStyleSheet("""
            QPushButton {
                background: #7C3AED;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 14px;
                text-align: left;
            }
            QPushButton:hover { background: #6D28D9; }
            QPushButton:pressed { background: #5B21B6; }
        """)
        new_chat_btn.clicked.connect(self._new_conversation)
        sidebar_layout.addWidget(new_chat_btn)

        sidebar_layout.addStretch()

        # Status indicator
        self.status_label = QLabel("● Connecting…")
        self.status_label.setFont(QFont("Inter", 9))
        self.status_label.setStyleSheet("color: #6B7280;")
        sidebar_layout.addWidget(self.status_label)

        root.addWidget(sidebar)

        # ── Main content area ─────────────────────────────────────────────────
        content = QFrame()
        content.setStyleSheet("background: #FAFAFA; border: none;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Top bar
        top_bar = QFrame()
        top_bar.setFixedHeight(52)
        top_bar.setStyleSheet("""
            QFrame {
                background: #FFFFFF;
                border-bottom: 1px solid #E5E7EB;
            }
        """)
        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(20, 0, 20, 0)

        self.chat_title = QLabel("New conversation")
        self.chat_title.setFont(QFont("Inter", 13, QFont.Weight.Medium))
        self.chat_title.setStyleSheet("color: #111827;")
        top_bar_layout.addWidget(self.chat_title)

        top_bar_layout.addStretch()

        self.model_badge = QLabel("")
        self.model_badge.setFont(QFont("Inter", 10))
        self.model_badge.setStyleSheet("""
            background: #EDE9FE;
            color: #6D28D9;
            border-radius: 4px;
            padding: 3px 8px;
        """)
        top_bar_layout.addWidget(self.model_badge)

        content_layout.addWidget(top_bar)

        # Chat widget
        self.chat_widget = ChatWidget(self.agent)
        content_layout.addWidget(self.chat_widget, stretch=1)

        root.addWidget(content, stretch=1)

    def _make_separator(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: #2D2B3D; max-height: 1px; border: none;")
        return sep

    def _load_models(self):
        self.status_label.setText("● Connecting…")
        self.status_label.setStyleSheet("color: #6B7280;")
        models = self.agent.get_available_models()
        self.model_combo.clear()

        if models:
            self.model_combo.addItems(models)
            self.agent.set_model(models[0])
            self.model_badge.setText(models[0])
            self.status_label.setText("● Ollama online")
            self.status_label.setStyleSheet("color: #10B981;")
        else:
            self.model_combo.addItem("No models found")
            self.status_label.setText("● Ollama offline")
            self.status_label.setStyleSheet("color: #EF4444;")
            QMessageBox.warning(
                self,
                "Ollama not running",
                "Could not connect to Ollama.\n\n"
                "Make sure Ollama is installed and running:\n"
                "  ollama serve\n\n"
                "Then click 'Refresh models'."
            )

    def _on_model_changed(self, model: str):
        if model and model != "No models found":
            self.agent.set_model(model)
            self.model_badge.setText(model)

    def _new_conversation(self):
        self.agent.clear_history()
        self.chat_widget.clear_chat()
        self.chat_title.setText("New conversation")
