"""PDF adaptation of the original Desk components; original PortaPad owns QtPdf."""
from __future__ import annotations
import os
from html import escape
import sys
from pathlib import Path
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QAction, QActionGroup, QKeySequence, QIcon
from PyQt6.QtWidgets import (QApplication, QDialog, QFileDialog, QMenu, QMessageBox,
    QSplitter, QStackedWidget, QLabel, QWidget, QVBoxLayout)
from .reader import portapad as pdf
from .app_constants import APP_NAME, APP_VERSION, APP_ID, GITHUB_URL, ISSUES_URL
from .models.module import Module
from .models.module_repository import ModuleRepository
from .models.module_state_store import ModuleStateStore
from .models.workspace_folder import WorkspaceFolder
from .services.config_service import ConfigService
from .services.desk_appearance import normalise_theme, apply_application_palette, shell_stylesheet
from .services.project_registry import ProjectRegistry
from .services.runtime_paths import RuntimePaths
from .services.desktop_launcher import DesktopLauncher
from .services.filesystem_watcher import FilesystemWatcher
from .services.open_document_monitor import OpenDocumentMonitor
from .controllers.file_actions import FileActionsController
from .widgets.workspace.navigation import NavigationWidget
from .widgets.workspace.dashboard import DashboardWidget
from .widgets.workspace.folder_dashboard import FolderDashboard
from .widgets.workspace.inventory import DASHBOARD_LAYOUTS, normalise_layout
from .widgets.dialogs.projects_dialog import ProjectsDialog
from .widgets.dialogs.first_run_dialog import FirstRunWizard
from .widgets.dialogs.about_dialog import AboutDialog
from .widgets.dialogs.closing_dialog import ClosingDialog
from .widgets.loading_indicator import LoadingIndicator
from .widgets.window_parts.document_tabs import DocumentTabsMixin
from .widgets.document_tab_bar import DocumentTabBar
from .widgets.window_parts.help_actions import HelpActionsMixin
from .widgets.window_parts.navigation_history import NavigationHistoryMixin
from .widgets.shell_ribbon import ShellRibbon

# Vendor entry point remains unused. Isolate identity and configuration before
# constructing any original reader window. Never migrate old Porta/PortaDesk data.
pdf.APP_NAME, pdf.APP_VERSION, pdf.APP_ID = APP_NAME, APP_VERSION, APP_ID
pdf.GITHUB_URL, pdf.ISSUES_URL = GITHUB_URL, ISSUES_URL
def config_locations():
    if sys.platform == 'win32':
        root = Path(os.environ.get('APPDATA') or Path.home()/'AppData/Roaming')
    else:
        xdg = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config').expanduser()
        root = xdg if xdg.is_absolute() else Path.home()/'.config'
    root = root/'brunonlinespace'/'portadesk2'
    return str(root), str(root/'reader.json')
pdf.platform_config_locations = config_locations
pdf.legacy_config_file = lambda: str(Path(config_locations()[0])/'no-legacy-migration')

class ReaderWindow(HelpActionsMixin, DocumentTabsMixin, NavigationHistoryMixin, pdf.Portapad):
    """A top-level PortaPad window; never embeds a second QMainWindow or PDF page host."""
    SIDEBAR_MIN_WIDTH = 240
    CONTENT_MIN_WIDTH = 420
    _NAV_TAB_PREFIX = 'nav:'
    _NAV_DASHBOARD_TOKEN = 'nav:dashboard'
    _NAV_FOLDER_PREFIX = 'nav:folder:'
    def __init__(self, runtime, config, registry, project_id=None, initial_file=None):
        self.runtime = runtime
        self.config = config
        self.registry = registry
        self.project_id = project_id or registry.active_project_id
        self.library_root = registry.get(self.project_id).folder
        self.editor_manager = self  # Desk mixin/file action interface; no embedded editor.
        self.current_module = None
        self.current_folder = None
        self._desk_ready = False
        self.quick_tour_dialog = None
        self._navigation_back_in_progress = False
        self._navigation_current = None
        self._navigation_pending = None
        self._navigation_record_scheduled = False
        self._navigation_history = []
        self._forward_history = []
        self._view_states = {}
        self._stale_paths = set()
        self._focus_snapshot = None
        self._folder_page = None
        self._manual_refresh = False
        self._restoring = True
        self._pending_restore = None
        self._loading_pdf = False
        self._desk_closing = False
        self._sidebar_visible = bool(config.get("show_sidebar", True))
        self._contents_share = config.get("contents_share", 0.5)
        super().__init__()
        self.setWindowIcon(QIcon(str(self.runtime.icon_path)))
        self.resize(config.get_int("window_width",1350,minimum=680), config.get_int("window_height",850,minimum=460))
        if config.get("window_maximized",False): self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)
        self._build_desk()
        self._apply_desk_appearance(normalise_theme(self.config.get("application_theme")))
        self._desk_ready = True
        self._restore_workspace()
        self._install_watcher()
        if initial_file:
            self._pending_restore = None
            self.load_file(initial_file)
        else:
            self.show_dashboard()
        self._restoring = False

    # The native PDF view, QPdfDocument, Contents model, load transaction,
    # page/zoom controls and shutdown all come from PortaPad's original class.
    def load_preferences(self):
        super().load_preferences()
        self.layout_mode = 1
        self.use_app_menu = True
    def apply_layout_mode(self):
        # Vendor construction uses its original layout. Thereafter the reader
        # lives in the Desk context stack and must not be moved out of it.
        if not self._desk_ready:
            super().apply_layout_mode()
    def new_window(self, file_path=None):
        if isinstance(file_path,bool): file_path=None
        w=ReaderWindow(self.runtime,self.config,self.registry,self.project_id,file_path)
        w.show(); return w
    def open_file(self):
        paths,_=QFileDialog.getOpenFileNames(self,'Open External PDF',str(self.library_root),'PDF files (*.pdf)')
        if paths:
            self.load_file(paths[0])
            for path in paths[1:]: self.new_window(path)
    def open_github_repository(self):
        return self.desktop_launcher.open_url(GITHUB_URL)
    def report_an_issue(self):
        return self.desktop_launcher.open_url(ISSUES_URL)
    def show_about_dialog(self):
        if self.about_dialog is not None:
            self.about_dialog.show(); self.about_dialog.raise_(); self.about_dialog.activateWindow(); return
        dialog=AboutDialog(self.runtime.icon_path, Path(config_locations()[0]), self, desktop_launcher=self.desktop_launcher)
        self.about_dialog=dialog
        dialog.finished.connect(lambda _:setattr(self,'about_dialog',None))
        dialog.finished.connect(dialog.deleteLater)
        dialog.show()
    def _action(self, menu, text, key, callback, checked=None):
        action=QAction(text,self)
        if key: action.setShortcut(QKeySequence(key))
        if checked is not None:
            action.setCheckable(True); action.setChecked(checked)
            action.triggered.connect(callback)
        else:
            action.triggered.connect(lambda _=False:callback())
        action.setIconVisibleInMenu(False)
        menu.addAction(action)
        return action
    def _build_desk(self):
        self.repository=ModuleRepository(self)
        self.open_monitor=OpenDocumentMonitor(self)
        self.open_monitor.path_changed.connect(self._backing_changed)
        self.states=ModuleStateStore(self.repository,self)
        self.desktop_launcher=DesktopLauncher(self.runtime,self)
        self.navigation=NavigationWidget(self.library_root,self.repository,self.states,self)
        self.dashboard=DashboardWidget(self.repository,self.states,self,mode=self.config.get("dashboard_layout"))
        self.dashboard.reset_workspace(self.library_root)
        self.dashboard.manage_workspaces_requested.connect(self.manage_workspaces)
        self.dashboard.document_context_requested.connect(self._document_context)
        self.file_actions=FileActionsController(self.library_root,self.repository,self.states,self,self.desktop_launcher,parent_widget=self,parent=self)
        self.file_actions.status_message.connect(lambda msg:self.statusBar().showMessage(msg,5000))
        self.file_actions.folder_renamed.connect(self._folder_renamed)
        self.file_actions.folder_removed.connect(lambda path:self.show_dashboard() if self.current_folder==Path(path) else None)
        self.repository.module_path_changed.connect(self._path_changed)
        self.repository.module_removed.connect(self._module_removed)
        self.repository.module_changed.connect(self._update_document_tab)
        self.navigation.dashboard_requested.connect(self.show_dashboard)
        self.navigation.refresh_requested.connect(self.refresh_workspace)
        self.navigation.folder_requested.connect(self.open_folder)
        self.navigation.module_requested.connect(self.open_module)
        self.navigation.module_move_requested.connect(self.file_actions.move_module)
        self.navigation.external_files_import_requested.connect(self.file_actions.import_files)
        self.dashboard.module_open_requested.connect(self.open_module)
        self.dashboard.module_preview_requested.connect(self.file_actions.open_external_editor)
        self.dashboard.module_split_requested.connect(self.open_module)
        self.dashboard.module_remove_requested.connect(self.file_actions.remove_module)
        self.dashboard.refresh_requested.connect(self.refresh_workspace)
        self.dashboard.create_file_requested.connect(lambda:self.import_dialog(self.library_root))
        self.dashboard.create_folder_requested.connect(lambda:self.file_actions.create_folder(self.library_root))
        self.dashboard.external_files_dropped.connect(lambda paths:self.file_actions.import_files(paths,self.library_root))
        self.dashboard.sort_mode_changed.connect(lambda _ :self._save_workspace())
        self.dashboard.view_mode_changed.connect(lambda _ :self._save_workspace())
        self.main_layout.removeWidget(self.reader_splitter)
        self.main_layout.removeWidget(self.toolbar)
        # Keep the original reader toolbar in the PDF-only stack, not as a
        # competing application command shell. It contains the native controls.
        self.menu_buttons_container.hide()
        self.reader_surface=QWidget(self)
        reader_layout=QVBoxLayout(self.reader_surface); reader_layout.setContentsMargins(0,0,0,0)
        self.file_header=QLabel(); self.file_header.setObjectName("deskFileHeader"); self.file_header.setTextFormat(Qt.TextFormat.RichText)
        self.file_header.setWordWrap(True)
        self.file_header.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        reader_layout.addWidget(self.file_header)
        reader_layout.addWidget(self.reader_splitter,1)
        reader_layout.addWidget(self.toolbar)
        # Share one horizontal sidebar allocation; the internal divider is vertical.
        self.side_panel=QSplitter(Qt.Orientation.Vertical,self)
        self.side_panel.setChildrenCollapsible(False)
        self.side_panel.setMinimumWidth(self.SIDEBAR_MIN_WIDTH)
        self.side_panel.addWidget(self.navigation)
        self.side_panel.addWidget(self.contents_panel)
        self.side_panel.setStretchFactor(0,1); self.side_panel.setStretchFactor(1,1)
        self.side_panel.splitterMoved.connect(self._save_contents_share)
        self.stack=QStackedWidget(self); self.stack.addWidget(self.dashboard); self.stack.addWidget(self.reader_surface)
        self.splitter=QSplitter(Qt.Orientation.Horizontal,self); self.splitter.setChildrenCollapsible(False)
        self.content_panel=QWidget(self)
        self.content_panel.setMinimumWidth(self.CONTENT_MIN_WIDTH)
        self.content_panel.setObjectName("deskMain")
        self.content_panel.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        content_layout=QVBoxLayout(self.content_panel); content_layout.setContentsMargins(0,0,0,0); content_layout.setSpacing(5)
        self.splitter.addWidget(self.side_panel); self.splitter.addWidget(self.content_panel)
        self.splitter.setOpaqueResize(False)
        self.splitter.setStretchFactor(1,1); self.splitter.setSizes([260,1090])
        self.document_tabs=DocumentTabBar(self); self.document_tabs.setDocumentMode(True); self.document_tabs.setTabsClosable(True); self.document_tabs.setExpanding(False)
        self.document_tabs.setObjectName("deskDocumentTabs")
        self.document_tabs.currentChanged.connect(self._activate_document_tab)
        self.document_tabs.tabCloseRequested.connect(self._close_document_tab)
        self._setup_commands()
        # Full-width command surface: both sidebar and document area start below it.
        self.main_layout.addWidget(self.shell_ribbon)
        content_layout.addWidget(self.document_tabs)
        self.startup_indicator=LoadingIndicator(self,compact=True)
        content_layout.addWidget(self.startup_indicator)
        content_layout.addWidget(self.stack,1)
        self.main_layout.addWidget(self.splitter,1)
        self.navigation.setObjectName("deskSidebar")
        self.navigation.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.navigation.workspace_label.setObjectName("deskSidebarHeading")
        self.navigation.tree.setObjectName("deskWorkspaceTree")
        self.stack.setObjectName("deskMain")
        self.stack.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.navigation.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.navigation.tree.customContextMenuRequested.connect(self._tree_context)
        self.file_header.setVisible(bool(self.config.get('show_file_header',True)))
        self.splitter.splitterMoved.connect(lambda *_:self._save_splitter())
        self._set_sidebar_position(self.config.get('sidebar_position','left'),persist=False)
        self.shell_ribbon.set_collapsed(bool(self.config.get('ribbon_collapsed',False)),emit=False)
        self.shell_ribbon.collapsed_changed.connect(lambda v:self.config.set('ribbon_collapsed',v,save=True) if self._focus_snapshot is None else None)
        self._sync_tabs_mode_ui()
        self._sync_sidebar()

    def _apply_desk_appearance(self, selected):
        self.setStyleSheet(shell_stylesheet(selected))
        for mode, action in self.theme_actions.items():
            action.setChecked(mode == selected)

    def _set_application_theme(self, selected):
        selected = normalise_theme(selected)
        self.config.set('application_theme', selected, save=True)
        apply_application_palette(QApplication.instance(), selected)
        for window in tuple(pdf.OPEN_WINDOWS):
            if isinstance(window, ReaderWindow) and window._desk_ready and not window._is_closing:
                window._apply_desk_appearance(selected)

    def _setup_commands(self):
        # Desk shared ordering, with PortaPad-specific reader actions retained.
        bar = self.app_menu_bar
        bar.setNativeMenuBar(True)
        for menu in (self.file_menu, self.navigation_menu, self.view_menu, self.help_menu):
            for action in tuple(menu.actions()):
                menu.removeAction(action)
        bar.removeAction(self.help_menu.menuAction())
        self.open_action.setText('Open External PDF…')
        self.open_action.setShortcut(QKeySequence('Ctrl+Alt+Shift+O'))
        self.close_document_action.setText('Close Tab')
        self.close_document_action.setShortcut(QKeySequence('Ctrl+W'))
        self.new_window_action.setText('New Window…')
        self.new_window_action.setShortcut(QKeySequence('Ctrl+Alt+Shift+N'))
        self.previous_page_action.setText('Previous Page')
        self.next_page_action.setText('Next Page')
        self.goto_page_action.setText('Go To Page…')
        self.contents_action.setText('Contents')
        self.fit_width_action.setText('Fit Width')
        self.fit_page_action.setText('Fit Page')
        for action,hint in ((self.previous_page_action,'Left Arrow'),(self.next_page_action,'Right Arrow'),(self.goto_page_action,'G'),(self.contents_action,'C'),(self.fit_width_action,'W'),(self.fit_page_action,'P')):
            action.setToolTip(f'{action.text()} ({hint}; PDF view)')
        self.back_action.setText('PDF Back')
        self.forward_action.setText('PDF Forward')
        self.status_bar_action.setText('Show Status')
        self.status_bar_action.setShortcut(QKeySequence('Ctrl+Alt+Shift+S'))
        self.duplicate_action.setShortcut(QKeySequence('Ctrl+Shift+D'))
        self.external_action.setShortcut(QKeySequence('Ctrl+Shift+E'))
        self.folder_action.setShortcut(QKeySequence('Ctrl+Shift+O'))
        actions = {}
        file = self.file_menu
        self.workspace_menu = file.addMenu('Libraries')
        self.manage_workspaces_action = self._action(self.workspace_menu, 'Open / Manage Libraries', 'Ctrl+O', self.manage_workspaces)
        self.workspace_menu.aboutToShow.connect(self._rebuild_workspace_menu)
        self.workspace_menu.addAction(self.new_window_action)
        self._rebuild_workspace_menu()
        actions['workspace'] = self.workspace_menu.menuAction()
        actions['refresh'] = self._action(file, 'Refresh Library', 'Ctrl+Shift+F5', self.refresh_workspace)
        file.addSeparator()
        actions['new_folder'] = self._action(file, 'New Folder', 'Ctrl+Shift+N', lambda:self.file_actions.create_folder(self.current_folder or self.library_root))
        actions['import'] = self._action(file, 'Import PDF…', 'Ctrl+Alt+Shift+I', lambda:self.import_dialog(self.current_folder or self.library_root))
        file.addAction(self.open_action)
        file.addSeparator(); file.addAction(self.more_actions_menu.menuAction())
        file.addSeparator(); file.addAction(self.join_pdfs_action); file.addAction(self.print_action)
        file.addSeparator(); file.addAction(self.exit_action)
        nav = self.navigation_menu
        actions['dashboard'] = self._action(nav, 'Dashboard', 'Ctrl+Shift+W', self.show_dashboard)
        actions['previous_file'] = self._action(nav, 'Previous File', 'Ctrl+Up', lambda:self.navigation.navigate_adjacent_module(-1))
        actions['next_file'] = self._action(nav, 'Next File', 'Ctrl+Down', lambda:self.navigation.navigate_adjacent_module(1))
        actions['workspace_back'] = self._action(nav,'Library Back','Alt+Up',self._desk_back)
        actions['workspace_forward'] = self._action(nav,'Library Forward','Alt+Down',self._desk_forward)
        nav.addSeparator()
        nav.addAction(self.previous_page_action); nav.addAction(self.next_page_action); nav.addAction(self.goto_page_action)
        nav.addSeparator(); nav.addAction(self.back_action); nav.addAction(self.forward_action)
        nav.addSeparator()
        actions['context_tab'] = self._action(nav,'Open Tab','Ctrl+T',self._open_context_tab)
        nav.addAction(self.close_document_action)
        actions['previous_context'] = self._action(nav,'Previous Tab','Ctrl+Shift+Tab',lambda:self._cycle_context_tab(-1))
        actions['next_context'] = self._action(nav,'Next Tab','Ctrl+Tab',lambda:self._cycle_context_tab(1))
        view = self.view_menu
        actions['fullscreen'] = self._action(view,'Full Screen','F11',lambda v:self.showFullScreen() if v else self.showNormal(),False)
        actions['focused'] = self._action(view,'Focused Mode','F10',self._focused,False)
        view.addSeparator()
        view.addAction(self.status_bar_action)
        actions['sidebar']=self._action(view,'Show Sidebar','F9',self._set_sidebar_visible,self._sidebar_visible)
        view.addAction(self.contents_action)
        actions['file_header'] = self._action(view,'File Header','Ctrl+Alt+Shift+F',self._set_header,bool(self.config.get('show_file_header',True)))
        view.addSeparator()
        for action in (self.zoom_in_action,self.zoom_out_action,self.actual_size_action): view.addAction(action)
        view.addSeparator(); view.addAction(self.fit_width_action); view.addAction(self.fit_page_action)
        settings = bar.addMenu('&Settings'); self.settings_menu = settings
        appearance_menu=settings.addMenu('App Theme')
        self.theme_actions={}
        self.theme_group=QActionGroup(self); self.theme_group.setExclusive(True)
        selected=normalise_theme(self.config.get('application_theme'))
        for mode in ('light','dark'):
            action=self._action(appearance_menu,mode.title(),'',lambda checked,m=mode:self._set_application_theme(m) if checked else None,selected==mode)
            self.theme_group.addAction(action); self.theme_actions[mode]=action
        settings.addSeparator()
        dashboard_menu=settings.addMenu('App Dashboard')
        self.dashboard_layout_actions={}
        group=QActionGroup(dashboard_menu); group.setExclusive(True)
        self.dashboard_layout_actions['dashboard_layout']={}
        current=normalise_layout(self.config.get('dashboard_layout'))
        for mode,title in DASHBOARD_LAYOUTS:
            action=self._action(dashboard_menu,title,'',lambda checked,m=mode:self._set_dashboard_layout('dashboard_layout',m) if checked else None,current==mode)
            group.addAction(action); self.dashboard_layout_actions['dashboard_layout'][mode]=action
        sidebar=settings.addMenu('App Sidebar')
        sidebar_group=QActionGroup(self); sidebar_group.setExclusive(True); self.sidebar_position_actions={}
        for pos in ('left','right'):
            action=self._action(sidebar,pos.title()+' Sidebar','',lambda _v,p=pos:self._set_sidebar_position(p),self.config.get('sidebar_position','left')==pos)
            sidebar_group.addAction(action); self.sidebar_position_actions[pos]=action; actions[pos+'_sidebar']=action
        self._action(sidebar,'Toggle Sidebar Position','Shift+F9',lambda:self._set_sidebar_position('right' if self.splitter.indexOf(self.side_panel)==0 else 'left'))
        settings.addSeparator(); launch=settings.addMenu('App Launch Screen'); launch_group=QActionGroup(self); launch_group.setExclusive(True)
        for mode,label in [('dashboard','Dashboard'),('last_file','Last File')]:
            action=self._action(launch,label,'',lambda _v,m=mode:self.config.set('app_launch_screen',m,save=True),self.config.get('app_launch_screen')==mode); launch_group.addAction(action)
        tabs=settings.addMenu('App File Launch'); self.tabs_actions={}; group=QActionGroup(self); group.setExclusive(True)
        for name in ('enabled','disabled'):
            action=self._action(tabs,'Tabs '+name.title(),'',lambda _v,n=name:self._set_tabs_enabled(n=='enabled'),self._tabs_enabled()==(name=='enabled'))
            group.addAction(action); self.tabs_actions[name]=action
        # Ribbon convenience action; no duplicate command in the AppMenu.
        self.app_tabs_toggle_action=QAction('Tabs Enabled',self); self.app_tabs_toggle_action.triggered.connect(self._toggle_tabs_mode)
        settings.addSeparator(); drop=settings.addMenu('App Drag-and-Drop')
        for mode in ('active_window','new_window'): drop.addAction(self.drop_behaviour_actions[mode])
        bar.addMenu(self.help_menu)
        self.help_menu.addAction(self.documentation_action)
        self.help_menu.addSeparator()
        actions['tour'] = self._action(self.help_menu, 'Quick Tour…', 'Shift+F1', self._show_quick_tour)
        self.help_menu.addAction(self.keyboard_shortcuts_action)
        self.help_menu.addSeparator()
        actions['github'] = self._action(self.help_menu, 'GitHub Repository', '', self.open_github_repository)
        actions['issues'] = self._action(self.help_menu, 'Raise an Issue', '', self.report_an_issue)
        actions['github'].setToolTip(GITHUB_URL)
        actions['issues'].setToolTip(ISSUES_URL)
        self.help_menu.setToolTipsVisible(True)
        self.help_menu.addSeparator()
        about=QAction('About PortaDesk',self); about.setMenuRole(QAction.MenuRole.AboutRole); about.triggered.connect(self.show_about_dialog); self.help_menu.addAction(about)
        actions.update({'open':self.open_action,'new_window':self.new_window_action,'close':self.close_document_action,'duplicate':self.duplicate_action,'rename':self.rename_action,'delete':self.delete_action,'external':self.external_action,'folder':self.folder_action,'properties':self.properties_action,'join':self.join_pdfs_action,'print':self.print_action,'exit':self.exit_action,'previous_page':self.previous_page_action,'next_page':self.next_page_action,'pdf_back':self.back_action,'pdf_forward':self.forward_action,'goto':self.goto_page_action,'status':self.status_bar_action,'contents':self.contents_action,'zoom_in':self.zoom_in_action,'zoom_out':self.zoom_out_action,'actual_size':self.actual_size_action,'fit_width':self.fit_width_action,'fit_page':self.fit_page_action,'tabs':self.app_tabs_toggle_action,'docs':self.documentation_action,'shortcuts':self.keyboard_shortcuts_action,'about':about})
        self.desk_actions=actions
        self.shell_ribbon=ShellRibbon(actions,self)

    def _rebuild_workspace_menu(self):
        for action in tuple(self.workspace_menu.actions()):
            if action not in (self.manage_workspaces_action,self.new_window_action):
                self.workspace_menu.removeAction(action); action.deleteLater()
        if hasattr(self,'workspace_action_group'): self.workspace_action_group.deleteLater()
        self.workspace_action_group=QActionGroup(self.workspace_menu); self.workspace_action_group.setExclusive(True)
        self.workspace_menu.addSeparator()
        for workspace in self.registry.projects:
            action=QAction(workspace.name,self.workspace_menu); action.setCheckable(True)
            action.setChecked(workspace.project_id==self.project_id); action.setToolTip(str(workspace.folder))
            action.triggered.connect(lambda _v=False,pid=workspace.project_id:self._switch_project(pid))
            self.workspace_action_group.addAction(action); self.workspace_menu.addAction(action)

    def _set_dashboard_layout(self,key,mode):
        mode=normalise_layout(mode)
        self.config.set(key,mode,save=True)
        panel=self.dashboard
        if panel is not None: panel.set_view_mode(mode)
        self.dashboard_layout_actions[key][mode].setChecked(True)

    def _set_header(self,v):
        self.file_header.setVisible(v); self.config.set('show_file_header',v,save=True)
    def _save_splitter(self):
        if self._focus_snapshot is None and self._desk_ready and not self.side_panel.isHidden():
            self.config.set('sidebar_width',max(self.SIDEBAR_MIN_WIDTH,self.splitter.sizes()[self.splitter.indexOf(self.side_panel)]),save=True)
    def _set_sidebar_position(self,position,persist=True):
        if position not in ('left','right'): return
        sizes=self.splitter.sizes(); old=self.splitter.indexOf(self.side_panel)
        saved_width=self.config.get_int('sidebar_width',260,minimum=self.SIDEBAR_MIN_WIDTH)
        width=sizes[old] if persist and len(sizes)==2 and sizes[old]>0 else saved_width
        available=max(0,self.splitter.width()-self.splitter.handleWidth())
        width=max(self.SIDEBAR_MIN_WIDTH,min(width,available-self.CONTENT_MIN_WIDTH))
        self.splitter.insertWidget(0 if position=='left' else 1,self.side_panel)
        self.splitter.setStretchFactor(self.splitter.indexOf(self.side_panel),0); self.splitter.setStretchFactor(self.splitter.indexOf(self.content_panel),1)
        self.splitter.setSizes([width,max(self.CONTENT_MIN_WIDTH,available-width)] if position=='left' else [max(self.CONTENT_MIN_WIDTH,available-width),width])
        if hasattr(self,'sidebar_position_actions'): self.sidebar_position_actions[position].setChecked(True)
        if persist:self.config.set('sidebar_position',position,save=True)
    def _save_contents_share(self,*_):
        if self._focus_snapshot is not None or self.navigation.isHidden() or self.contents_panel.isHidden(): return
        sizes=self.side_panel.sizes()
        if sum(sizes)>0:
            self._contents_share=sizes[1]/sum(sizes)
            self.config.set('contents_share',self._contents_share,save=True)
    def _restore_contents_share(self):
        if self.navigation.isHidden() or self.contents_panel.isHidden(): return
        total=max(2,self.side_panel.height())
        try: share=max(.1,min(.9,float(self._contents_share)))
        except (TypeError,ValueError): share=.5
        bottom=int(total*share); self.side_panel.setSizes([total-bottom,bottom])
    def _sync_sidebar(self):
        if not hasattr(self,'side_panel'): return
        focused=self._focus_snapshot is not None
        nav=self._sidebar_visible and not focused
        contents=bool(self.current_module is not None and self.show_contents and not focused)
        previously_both=not self.navigation.isHidden() and not self.contents_panel.isHidden()
        self.navigation.setVisible(nav); self.contents_panel.setVisible(contents)
        self.side_panel.setVisible(nav or contents)
        if nav and contents and not previously_both: QTimer.singleShot(0,self._restore_contents_share)
    def _set_sidebar_visible(self,visible):
        self._sidebar_visible=bool(visible)
        self.config.set('show_sidebar',self._sidebar_visible,save=True)
        self._sync_sidebar()
    def apply_contents_visibility(self,*,persist=False):
        if not hasattr(self,'side_panel'): return super().apply_contents_visibility(persist=persist)
        self.update_contents_surfaces(); self.update_contents_empty_state(); self._sync_sidebar()
        if persist:self.save_preferences({'show_contents':self.show_contents})
    def restore_contents_splitter_width(self):
        if not hasattr(self,'side_panel'): return super().restore_contents_splitter_width()
        self._restore_contents_share()
    def _focused(self,checked):
        if checked and self._focus_snapshot is None:
            self._focus_snapshot=(not self.app_status_bar.isHidden(),not self.file_header.isHidden(),self.shell_ribbon._collapsed,self.splitter.sizes())
            self.app_status_bar.hide(); self.file_header.hide(); self.shell_ribbon.set_collapsed(True,emit=False); self._sync_sidebar()
        elif not checked and self._focus_snapshot is not None:
            status,header,collapsed,sizes=self._focus_snapshot; self._focus_snapshot=None
            self.app_status_bar.setVisible(status); self.file_header.setVisible(header); self.shell_ribbon.set_collapsed(collapsed,emit=False); self._sync_sidebar(); self.splitter.setSizes(sizes)
    def _install_watcher(self):
        self.watcher=FilesystemWatcher(self.library_root,self.repository,parent=self)
        self.file_actions.switch_workspace_root(self.library_root,self.watcher)
        self.watcher.folders_discovered.connect(self.navigation.set_disk_folders)
        self.watcher.folders_discovered.connect(self.dashboard.set_disk_folders)
        self.watcher.scan_started.connect(self._scan_started)
        self.watcher.scan_finished.connect(self._scan_finished)
        self.watcher.scan_failed.connect(self._scan_failed)
        self._scan_started()
        self.watcher.start()
    def _scan_started(self):
        self.navigation.set_loading(True); self.dashboard.set_loading(True)
        message='Refreshing library in background…' if self._manual_refresh else 'Loading library…'
        self.startup_indicator.start(message,'Scanning PDF files and folders.')
        self.statusBar().showMessage(message)
    def _scan_finished(self,count):
        self.startup_indicator.stop(); self.navigation.set_loading(False); self.dashboard.set_loading(False)
        self.statusBar().showMessage(f'{"Refreshed" if self._manual_refresh else "Loaded"} {count} PDF files',5000); self._manual_refresh=False
        if self._pending_restore:
            file,folder=self._pending_restore; self._pending_restore=None
            if file and self.repository.get(file): self.open_module(file)
            elif folder and Path(folder).is_dir(): self.open_folder(folder)
        self._save_workspace()
    def _scan_failed(self,message):
        self.startup_indicator.stop(); self.navigation.set_loading(False); self.dashboard.set_loading(False); self._manual_refresh=False
        QMessageBox.warning(self,'Library Scan Failed',message)
    def refresh_workspace(self):
        self._manual_refresh=True; self.watcher.request_rescan()
    def _save_workspace(self):
        if not self._desk_ready or self._restoring: return
        old=self.registry.get(self.project_id).state
        file=str(self.current_module.path) if self.current_module is not None and not self.current_module.external else old.get('last_opened_file')
        folder=str(self.current_folder) if self.current_folder is not None else old.get('last_opened_folder')
        state={'collapsed_folders':list(self.navigation.collapsed_folders()),'last_opened_file':file,'last_opened_folder':folder}
        state.update(dashboard_search=self.dashboard.search_input.text(),dashboard_sort=self.dashboard._sort_mode)
        self.registry.update_state(self.project_id,state,save=True)
    def _restore_workspace(self):
        state=self.registry.get(self.project_id).state
        self.navigation.restore_collapsed_folders(state.get('collapsed_folders',[]))
        self.dashboard.set_view_mode(self.config.get('dashboard_layout')); self.dashboard.set_sort_mode(state.get('dashboard_sort','modified')); self.dashboard.set_search_text(state.get('dashboard_search',''))
        if self.config.get('app_launch_screen')=='last_file': self._pending_restore=(state.get('last_opened_file'),state.get('last_opened_folder'))
    def manage_workspaces(self):
        self._save_workspace()
        dialog=ProjectsDialog(self.registry,self)
        if dialog.exec()!=QDialog.DialogCode.Accepted:
            self._rebuild_workspace_menu(); return
        result=self._switch_project(dialog.selected_project_id)
        self._rebuild_workspace_menu(); return result
    def _switch_project(self,project_id):
        self._save_workspace()
        target=self.registry.get(project_id)
        if target is None or not target.folder.is_dir():
            QMessageBox.warning(self,'Library Folder Unavailable','Relink this Library to an available folder before opening it.')
            self._rebuild_workspace_menu(); return
        if target.project_id==self.project_id: self.update_title(); return
        if not self.watcher.stop(timeout_ms=3000):
            self.watcher.resume_after_cancelled_stop()
            QMessageBox.warning(self,'Library Switch Cancelled','The current scanner did not stop safely.'); self._rebuild_workspace_menu(); return
        self._restoring=True
        self.show_dashboard(); self._close_folder(); self._reset_document_tabs()
        externals=[m for m in self.repository if m.external]
        self.open_monitor.clear()
        super().reset_document_state()
        self.repository.clear()
        self.project_id=target.project_id; self.registry.set_active(target.project_id); self.library_root=target.folder
        self.navigation.switch_workspace_root(self.library_root)
        self.dashboard.reset_workspace(self.library_root)
        for m in externals:
            self.repository.add(m)
            self.open_monitor.register(m.path)
            if self._tabs_enabled():self._ensure_document_tab(m)
        self._navigation_history.clear(); self._forward_history.clear(); self._navigation_current=None
        self._restore_workspace(); self.watcher.deleteLater(); self._install_watcher()
        self.show_dashboard(); self._restoring=False; self.update_title()
    def import_dialog(self,folder):
        paths,_=QFileDialog.getOpenFileNames(self,'Import PDF into Library',str(folder),'PDF files (*.pdf)')
        if paths:self.file_actions.import_files(paths,folder)
    def _tree_context(self,pos):
        item=self.navigation.tree.itemAt(pos)
        if item is None:return
        raw=item.data(0,self.navigation.PATH_ROLE); kind=item.data(0,self.navigation.KIND_ROLE)
        if not raw:return
        path=Path(raw); menu=QMenu(self)
        if kind==self.navigation.KIND_MODULE:
            m=self.repository.get(path)
            if not m:return
            return self._document_context(m,self.navigation.tree.viewport().mapToGlobal(pos))
        elif kind==self.navigation.KIND_FOLDER:
            for text,fn in [('Open Folder',lambda:self.open_folder(path)),('Import PDF…',lambda:self.import_dialog(path)),('New Folder',lambda:self.file_actions.create_folder(path)),('Open Externally',lambda:self.file_actions.open_folder_external(path)),('Rename Folder',lambda:self.file_actions.rename_folder(path)),('Delete Folder',lambda:self.file_actions.remove_folder(path))]:menu.addAction(text).triggered.connect(lambda _=False,f=fn:f())
        menu.exec(self.navigation.tree.viewport().mapToGlobal(pos))
    def _document_context(self,m,global_pos):
        menu=QMenu(self)
        for text,fn in [('Open',lambda:self.open_module(m)),('Duplicate File',lambda:self.file_actions.duplicate_module(m)),('Rename…',lambda:self.file_actions.rename_module(m)),('Delete File',lambda:self.file_actions.remove_module(m)),('Open Externally',lambda:self.file_actions.open_external_editor(m)),('Open Containing Folder',lambda:self.file_actions.open_module_folder(m)),('Properties',lambda:self._properties_for(m))]:
            menu.addAction(text).triggered.connect(lambda _=False,f=fn:f())
        menu.exec(global_pos)
    def _properties_for(self,m):
        # Use the same authoritative PDF Properties implementation, not a smaller dialog.
        if self.open_module(m):self.show_document_properties()
    def _restore_active_tab(self):
        if self.current_module is not None and self._tabs_enabled():
            self._select_document_tab(self.current_module)
        elif self.current_folder is not None:
            self._show_folder_navigation_tab(self.current_folder)
        else:
            self._show_dashboard_navigation_tab()
    def _backing_changed(self,path):
        path=Path(path)
        self._stale_paths.add(path)
        if self.current_module is not None and self.current_module.path==path:
            self.statusBar().showMessage(f'PDF changed or disappeared on disk: {path.name}. Reopen to reload.',0)
            # Close the native backing handle immediately if the pathname is
            # missing; do not silently reload or discard a different tab.
            if not path.is_file():
                super().reset_document_state(); self.current_module=None; self.show_dashboard()
    def _remember_view(self):
        if self.current_module is not None and self.file_path and self.document.status()==pdf.QPdfDocument.Status.Ready:
            self._view_states[self.current_module.path]=(self.pdf_view.pageNavigator().currentPage(),self.pdf_view.zoomMode(),self.pdf_view.zoomFactor())
    def _restore_view(self,path):
        if path in self._view_states:
            page,mode,zoom=self._view_states[path]; self.pdf_view.setZoomMode(mode)
            if mode==pdf.QPdfView.ZoomMode.Custom:self.pdf_view.setZoomFactor(zoom)
            if self.document.pageCount():self.pdf_view.pageNavigator().jump(min(page,self.document.pageCount()-1),QPointF(),self.pdf_view.zoomFactor())
    def _record(self,token):
        if not self._navigation_back_in_progress and token!=self._navigation_current:self._forward_history.clear()
        self._queue_navigation_record(token)
    def _desk_back(self):
        self._commit_navigation_record(); previous=self._navigation_current
        self._navigate_back()
        if previous and self._navigation_current!=previous:self._forward_history.append(previous)
    def _desk_forward(self):
        self._commit_navigation_record()
        if not self._forward_history:return
        target=self._forward_history.pop(); previous=self._navigation_current; self._navigation_back_in_progress=True
        try:
            ok=self.show_dashboard() if target=='dashboard' else self.open_folder(Path(target[7:])) if target.startswith('folder:') else self.open_module(Path(target[9:]))
            if ok and previous:self._navigation_history.append(previous)
            elif not ok:self._forward_history.append(target)
        finally:self._navigation_back_in_progress=False
    def show_dashboard(self):
        if not self._desk_ready:return False
        self._remember_view(); self.current_module=None; self.current_folder=None
        self.stack.setCurrentWidget(self.dashboard); self.navigation.select_dashboard(); self._show_dashboard_navigation_tab(); self._record('dashboard'); self.update_title(); self._save_workspace(); self._sync_context_actions(); return True
    def _close_folder(self):
        if self._folder_page is not None:
            self.stack.removeWidget(self._folder_page); self._folder_page.deleteLater(); self._folder_page=None
    def open_folder(self,path):
        path=Path(path).resolve()
        if path==self.library_root:return self.show_dashboard()
        if not path.is_dir() or not path.is_relative_to(self.library_root):return None
        self._remember_view(); self._close_folder(); self.current_module=None; self.current_folder=path
        w=FolderDashboard(WorkspaceFolder(path,self.library_root),self.repository,self,mode="table"); self._folder_page=w
        w.document_context_requested.connect(self._document_context)
        w.module_open_requested.connect(self.open_module); w.module_split_requested.connect(self.open_module); w.module_preview_requested.connect(self.file_actions.open_external_editor); w.module_remove_requested.connect(self.file_actions.remove_module)
        w.create_file_requested.connect(self.import_dialog); w.create_folder_requested.connect(self.file_actions.create_folder); w.open_external_requested.connect(self.file_actions.open_folder_external); w.rename_folder_requested.connect(self.file_actions.rename_folder); w.remove_folder_requested.connect(self.file_actions.remove_folder); w.external_files_dropped.connect(self.file_actions.import_files)
        self.stack.addWidget(w); self.stack.setCurrentWidget(w); self.navigation.select_folder(path); self._show_folder_navigation_tab(path); self._record(f'folder:{path}'); self.update_title(); self._save_workspace(); self._sync_context_actions(); return w
    def load_file(self,file_path,show_error=True):
        if not self._desk_ready:return super().load_file(file_path,show_error)
        if self._loading_pdf:return False
        path=Path(file_path).expanduser().resolve()
        if path in self._stale_paths:
            if QMessageBox.question(self,'PDF Changed','The PDF changed on disk. Reload the current disk version?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:
                self._restore_active_tab(); return False
        self._remember_view(); self._loading_pdf=True
        try:
            if not super().load_file(str(path),show_error):
                self._restore_active_tab(); return False
            self._stale_paths.discard(path)
        finally:self._loading_pdf=False
        m=self.repository.get(path)
        if m is None:
            try: info=path.stat()
            except OSError:
                super().reset_document_state(); self.show_dashboard(); return False
            managed=path.is_relative_to(self.library_root)
            m=self.repository.add(Module(path,path.name,path.stem.replace('-',' ').replace('_',' ').title(),str(path.parent.relative_to(self.library_root)) if managed and path.parent!=self.library_root else '',info.st_ctime,info.st_mtime,info.st_size,external=not managed))
        self.current_module=m; self.current_folder=None; self.stack.setCurrentWidget(self.reader_surface)
        self.dashboard.record_recent(m)
        self.file_header.setText(f"<h2>{escape(m.display_name)}</h2>{escape(str(path))}"); self.navigation.select_module(path); self._restore_view(path)
        self.open_monitor.register(path)
        if self._tabs_enabled():self._select_document_tab(m)
        self._record(f'document:{path}'); self.update_title(); self._save_workspace(); self._sync_context_actions(); return True
    def open_module(self,module):
        m=module if isinstance(module,Module) else self.repository.get(module)
        if m is None:return None
        if self.load_file(m.path):return m
        return None
    def close_document(self):
        if not self._desk_ready:return super().close_document()
        self._close_context()
    def close_module(self,module):
        path=module.path if isinstance(module,Module) else Path(module).resolve()
        if self.file_path and Path(self.file_path)==path:
            super().reset_document_state()
        if self.current_module is not None and self.current_module.path==path:
            self.current_module=None; self.show_dashboard()
        self._remove_document_tab(path); self._view_states.pop(path,None)
        self.open_monitor.unregister(path)
        m=self.repository.get(path)
        if m is not None and m.external:self.repository.remove(path)
        return True
    def prepare_tabs_disabled(self):
        current=self.current_module.path if self.current_module else None
        for i in reversed(range(self.document_tabs.count())):
            token=self.document_tabs.tabData(i)
            if token and not str(token).startswith(self._NAV_TAB_PREFIX) and Path(token)!=current:self.close_module(Path(token))
        return True
    def close_pages_in_folder(self,folder):
        folder=Path(folder)
        paths=[Path(self.document_tabs.tabData(i)) for i in range(self.document_tabs.count()) if self.document_tabs.tabData(i) and not str(self.document_tabs.tabData(i)).startswith(self._NAV_TAB_PREFIX)]
        for path in paths:
            if path.is_relative_to(folder):self.close_module(path)
        return True
    def close_folder_page(self,folder):
        if self.current_folder and self.current_folder.is_relative_to(Path(folder)):self.show_dashboard(); self._close_folder()
    def _folder_renamed(self,old,new):
        if self.current_folder and self.current_folder.is_relative_to(Path(old)):self.open_folder(Path(new)/self.current_folder.relative_to(Path(old)))
    def _path_changed(self,module,old):
        old=Path(old); self._rebind_document_tab(old,module.path)
        self.open_monitor.rebind(old,module.path)
        if old in self._view_states:self._view_states[module.path]=self._view_states.pop(old)
        if self.file_path and Path(self.file_path)==old:
            self.current_module=None; self.load_file(module.path)
    def _module_removed(self,module):
        self._remove_document_tab(module.path)
        self.open_monitor.unregister(module.path)
        if self.file_path and Path(self.file_path)==module.path:
            super().reset_document_state()
        if self.current_module is not None and self.current_module.path==module.path:
            self.current_module=None; self.show_dashboard()
    def update_document_controls(self):
        super().update_document_controls()
        if getattr(self,'_desk_ready',False): self._sync_context_actions()
    def _sync_context_actions(self):
        if not self._desk_ready:return
        active=self.current_module is not None
        self._sync_sidebar()
        for action in [self.properties_action,self.print_action,self.duplicate_action,self.rename_action,self.delete_action,self.external_action,self.folder_action,self.contents_action,self.zoom_in_action,self.zoom_out_action,self.actual_size_action,self.fit_width_action,self.fit_page_action,self.previous_page_action,self.next_page_action,self.goto_page_action]:action.setEnabled(active)
        self.rename_action.setEnabled(True)
        self.more_actions_menu.setEnabled(True)
        if not active:
            self.back_action.setEnabled(False); self.forward_action.setEnabled(False)
        self.close_document_action.setEnabled(True)
    def update_title(self):
        if not self._desk_ready:return super().update_title()
        title=self.registry.get(self.project_id).name
        if self.current_module:title=f'{self.current_module.filename} — {"External" if self.current_module.external else title}'
        self.setWindowTitle(f'{title} — PortaDesk')
    def rename_current_file(self):
        if not self._desk_ready:return
        if self.navigation.tree.hasFocus():
            item=self.navigation.tree.currentItem()
            if item is not None:
                path=item.data(0,self.navigation.PATH_ROLE)
                kind=item.data(0,self.navigation.KIND_ROLE)
                if path and kind==self.navigation.KIND_FOLDER:
                    return self.file_actions.rename_folder(path)
                if path and kind==self.navigation.KIND_MODULE:
                    module=self.repository.get(path)
                    if module:return self.file_actions.rename_module(module)
        if self.current_module:return self.file_actions.rename_module(self.current_module)
        page=self.dashboard if self.stack.currentWidget() is self.dashboard else self._folder_page
        if page is not None and page._selected_path:
            module=self.repository.get(page._selected_path)
            if module:return self.file_actions.rename_module(module)
        if self.current_folder:return self.file_actions.rename_folder(self.current_folder)
    def delete_current_file(self):
        if self._desk_ready and self.current_module:self.file_actions.remove_module(self.current_module)
    def duplicate_current_file(self):
        if self._desk_ready and self.current_module:self.file_actions.duplicate_module(self.current_module)
    def open_externally(self):
        if self._desk_ready and self.current_module:self.file_actions.open_external_editor(self.current_module)
    def open_containing_folder(self):
        if self._desk_ready and self.current_module:self.file_actions.open_module_folder(self.current_module)
    def show_keyboard_shortcuts_dialog(self):
        if self.shortcuts_dialog is not None:
            self.shortcuts_dialog.show(); self.shortcuts_dialog.raise_(); self.shortcuts_dialog.activateWindow(); return
        groups=[]
        for menu in [self.file_menu,self.navigation_menu,self.view_menu,self.settings_menu,self.help_menu]:
            def rows(m):
                result=[]
                for a in m.actions():
                    if a.menu():result.extend(rows(a.menu()))
                    elif not a.shortcut().isEmpty():result.append((a.text().replace('&',''),a))
                return result
            groups.append((menu.title().replace('&',''),rows(menu)))
        groups.append(('PDF view',[(name,QKeySequence(key)) for name,key in [('Previous Page','Left'),('Next Page','Right'),('Go To Page','G'),('Contents','C'),('Fit Width','W'),('Fit Page','P')]]))
        dialog=pdf.KeyboardShortcutsDialog(groups,self); self.shortcuts_dialog=dialog; dialog.finished.connect(lambda _:setattr(self,'shortcuts_dialog',None)); dialog.show()
    def closeEvent(self,event):
        if not self._desk_ready: return super().closeEvent(event)
        if self._desk_closing:
            event.ignore(); return
        self._desk_closing=True
        closing=ClosingDialog(self)
        closing.start(); QApplication.processEvents()
        try:
            closing.set_stage('Saving your preferences…'); QApplication.processEvents()
            self._save_workspace()
            self.config.update({'window_width':self.normalGeometry().width(), 'window_height':self.normalGeometry().height(), 'window_maximized':self.isMaximized()},save=True)
            closing.set_stage('Stopping the library scanner…'); QApplication.processEvents()
            if not self.watcher.stop(timeout_ms=5000,pump_events=QApplication.processEvents):
                self.watcher.resume_after_cancelled_stop()
                event.ignore(); closing.close()
                QMessageBox.warning(self,'Close Cancelled','The library scanner did not stop safely. The library will resume scanning.'); return
            closing.set_stage('Closing PDF and releasing resources…'); QApplication.processEvents()
            self.open_monitor.clear()
            if self.quick_tour_dialog is not None: self.quick_tour_dialog.close()
            super().closeEvent(event)
        finally:
            closing.close(); closing.deleteLater()
            self._desk_closing=False

def run(args):
    app=QApplication([sys.argv[0]])
    app.setApplicationName(APP_NAME); app.setApplicationVersion(APP_VERSION); app.setOrganizationName('brunonlinespace'); app.setDesktopFileName(APP_ID)
    sys.excepthook=pdf.qt_exception_hook
    if not pdf.PDF_MODULE_AVAILABLE:pdf.show_missing_pdf_module_error(); return 1
    runtime=RuntimePaths.detect(Path(__file__).resolve().parents[1]/'main.py')
    app.setWindowIcon(QIcon(str(runtime.icon_path)))
    config=ConfigService(Path(config_locations()[0])/'workspace.json')
    apply_application_palette(app, normalise_theme(config.get('application_theme')))
    folder=runtime.resolve_workspace(config.get('workspace_path'))
    if not config.get('setup_completed'):
        wizard=FirstRunWizard(runtime)
        if wizard.exec()!=QDialog.DialogCode.Accepted:return 0
        folder=wizard.selected_workspace; config.update({'workspace_path':str(folder),'setup_completed':True},save=True)
    if not config.get('projects'): folder=runtime.ensure_writable_workspace(folder)
    registry=ProjectRegistry(config,folder)
    if not registry.active_project.folder.is_dir():
        QMessageBox.warning(None,'Library Unavailable','The registered library is unavailable. Relink it or choose another library.')
        dialog=ProjectsDialog(registry)
        if dialog.exec()!=QDialog.DialogCode.Accepted:return 0
        registry.set_active(dialog.selected_project_id)
    files=[a for a in args if not a.startswith('--')]
    window=ReaderWindow(runtime,config,registry,initial_file=files[0] if files else None); window.show()
    for path in files[1:]:window.new_window(path)
    if not config.get("quick_tour_seen", False):
        QTimer.singleShot(0, window._show_quick_tour)
    return app.exec()
