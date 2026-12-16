# -*- coding: utf-8 -*-
"""Copilot 本地化补丁器 安装程序（窗口界面）。

打包成单文件 exe 后：
  CopilotL10n-Setup.exe              安装向导
  CopilotL10n-Setup.exe --uninstall  卸载（安装目录内会生成“卸载 Copilot 本地化补丁器.exe”，即本程序副本）
  CopilotL10n-Setup.exe --silent     静默安装（跳过完成页的「立即启动」）
"""
from __future__ import annotations

import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path

import tkinter as tk
from tkinter import filedialog, font as tkfont

from PIL import Image, ImageDraw, ImageTk

APP_NAME = "Copilot 本地化补丁器"
APP_ID = "CopilotL10n"
APP_VER = "1.3.4"
EXE_NAME = "CopilotL10n.exe"
UNINST_EXE = "卸载 Copilot 本地化补丁器.exe"
DEFAULT_DIR = r"D:\CopilotL10n"
REG_KEY = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{APP_ID}"
POWERSHELL = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"

INK = "#101010"
SUB = "#666666"
FAINT = "#8c8c8c"
LINE = "#e8e8e8"
BG = "#ffffff"
PANEL = "#f6f6f6"
PRIMARY = "#111111"
PRIMARY_HOVER = "#2b2b2b"
GHOST = "#f2f2f2"
GHOST_HOVER = "#e8e8e8"
DISABLED = "#e2e2e2"
FONT = "Microsoft YaHei UI"
FONT_KO = "Malgun Gothic"

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass


# ---------------------------------------------------------------- 界面多语言

UI_LANGUAGES = [
    {"id": "zh-CN", "native": "简体中文"},
    {"id": "en-US", "native": "English"},
    {"id": "ja-JP", "native": "日本語"},
    {"id": "ko-KR", "native": "한국어"},
    {"id": "ru-RU", "native": "Русский"},
    {"id": "fr-FR", "native": "Français"},
    {"id": "de-DE", "native": "Deutsch"},
    {"id": "es-ES", "native": "Español"},
]

DEFAULT_LANG = "zh-CN"

I18N: dict[str, dict[str, str]] = {
    "zh-CN": {
        "title_install": "{name} 安装程序",
        "title_uninstall": "卸载 {name}",
        "btn_cancel": "取消",
        "btn_next": "下一步",
        "btn_back": "上一步",
        "btn_install": "安装",
        "btn_installing": "安装中…",
        "btn_done": "完成",
        "btn_browse": "浏览",
        "btn_uninstall": "卸载",
        "welcome_title": "安装 {name}",
        "welcome_desc": "把 GitHub Copilot 桌面客户端的界面换成你选择的语言。版本 {ver}。",
        "welcome_f1": "不改动原程序文件，运行时注入译文，随时可还原",
        "welcome_f2": "首次运行会自动定位已安装的 GitHub Copilot",
        "welcome_f3": "关闭窗口后驻留托盘，原程序照常启动",
        "welcome_note": "安装完成后可在「设置 → 应用」中卸载，也可运行安装目录内的卸载程序。",
        "license_title": "许可协议",
        "license_desc": "请在继续前阅读以下条款。",
        "license_agree": "我已阅读并同意上述条款",
        "location_title": "选择安装位置",
        "location_desc": "主程序、语言包与卸载程序都会放在这个目录。",
        "location_desktop": "在桌面创建快捷方式",
        "space_need": "需要约 45 MB",
        "space_free": "需要约 45 MB，目标磁盘可用 {free}",
        "space_low": "（空间不足）",
        "progress_title": "正在安装",
        "progress_desc": "请稍候，安装完成后会自动创建快捷方式。",
        "progress_prepare": "准备中…",
        "progress_extract": "正在展开文件  {i}/{total}",
        "progress_shortcut": "正在创建快捷方式…",
        "progress_registry": "正在注册卸载信息…",
        "progress_done": "安装完成。",
        "fail_prefix": "安装失败：",
        "done_title": "安装完成",
        "done_desc": "快捷方式已创建，可以从桌面或开始菜单启动。",
        "done_path": "安装位置：{dir}\n可执行文件：{exe}",
        "done_launch": "立即启动补丁器",
        "err_path": "请填写完整的安装路径",
        "uninstall_desc": "将删除 {dir} 下的程序文件、桌面与开始菜单快捷方式，并清理注册表中的卸载信息。译文缓存不受影响。",
        "uninstall_cleaning": "正在清理…",
        "uninstall_done": "已卸载。",
        "lang_title": "界面语言",
        "pick_dir_title": "选择安装位置",
    },
    "en-US": {
        "title_install": "Setup {name}",
        "title_uninstall": "Uninstall {name}",
        "btn_cancel": "Cancel",
        "btn_next": "Next",
        "btn_back": "Back",
        "btn_install": "Install",
        "btn_installing": "Installing…",
        "btn_done": "Finish",
        "btn_browse": "Browse",
        "btn_uninstall": "Uninstall",
        "welcome_title": "Install {name}",
        "welcome_desc": "Translates the GitHub Copilot desktop client interface into your language. Version {ver}.",
        "welcome_f1": "Original program files are untouched; translations are injected at runtime and can be restored anytime.",
        "welcome_f2": "Detects your installed GitHub Copilot automatically on first run.",
        "welcome_f3": "Stays in the tray after closing; the original program launches as usual.",
        "welcome_note": "You can uninstall later in Settings → Apps, or run the uninstaller in the install folder.",
        "license_title": "License Agreement",
        "license_desc": "Please read the following terms before continuing.",
        "license_agree": "I have read and agree to the terms above",
        "location_title": "Installation Location",
        "location_desc": "The main program, language packs and uninstaller will be placed in this folder.",
        "location_desktop": "Create a desktop shortcut",
        "space_need": "About 45 MB required",
        "space_free": "About 45 MB required; {free} free on target disk",
        "space_low": " (insufficient space)",
        "progress_title": "Installing",
        "progress_desc": "Please wait; shortcuts are created automatically when setup finishes.",
        "progress_prepare": "Preparing…",
        "progress_extract": "Extracting files  {i}/{total}",
        "progress_shortcut": "Creating shortcuts…",
        "progress_registry": "Registering uninstaller…",
        "progress_done": "Installation complete.",
        "fail_prefix": "Installation failed: ",
        "done_title": "Installation Complete",
        "done_desc": "Shortcuts created; launch from the desktop or Start Menu.",
        "done_path": "Install location: {dir}\nExecutable: {exe}",
        "done_launch": "Launch the patcher now",
        "err_path": "Please enter a complete installation path",
        "uninstall_desc": "Deletes program files, desktop and Start Menu shortcuts under {dir}, and removes the uninstall entry from the registry. Translation cache is kept.",
        "uninstall_cleaning": "Cleaning up…",
        "uninstall_done": "Uninstalled.",
        "lang_title": "Language",
        "pick_dir_title": "Choose Installation Location",
    },
    "ja-JP": {
        "title_install": "{name} セットアップ",
        "title_uninstall": "{name} アンインストール",
        "btn_cancel": "キャンセル",
        "btn_next": "次へ",
        "btn_back": "戻る",
        "btn_install": "インストール",
        "btn_installing": "インストール中…",
        "btn_done": "完了",
        "btn_browse": "参照",
        "btn_uninstall": "アンインストール",
        "welcome_title": "{name} をインストール",
        "welcome_desc": "GitHub Copilot デスクトップクライアントの画面を選んだ言語に切り替えます。バージョン {ver}。",
        "welcome_f1": "元のプログラムファイルは変更せず、実行時に訳文を注入します。いつでも復元できます。",
        "welcome_f2": "初回実行時に、インストール済みの GitHub Copilot を自動で検出します。",
        "welcome_f3": "ウィンドウを閉じてもトレイに常駐し、元のプログラムは通常どおり起動します。",
        "welcome_note": "インストール後は「設定 → アプリ」から、またはインストールフォルダ内のアンインストーラーで削除できます。",
        "license_title": "ライセンス契約",
        "license_desc": "続行する前に次の条項をお読みください。",
        "license_agree": "上記の条項を読み、同意します",
        "location_title": "インストール先の選択",
        "location_desc": "本体・言語パック・アンインストーラーはこのフォルダに配置されます。",
        "location_desktop": "デスクトップにショートカットを作成",
        "space_need": "約 45 MB 必要",
        "space_free": "約 45 MB 必要。対象ディスクの空き容量 {free}",
        "space_low": "（容量不足）",
        "progress_title": "インストール中",
        "progress_desc": "しばらくお待ちください。終了後にショートカットを自動作成します。",
        "progress_prepare": "準備中…",
        "progress_extract": "ファイルを展開中  {i}/{total}",
        "progress_shortcut": "ショートカットを作成中…",
        "progress_registry": "アンインストーラーを登録中…",
        "progress_done": "インストール完了。",
        "fail_prefix": "インストール失敗：",
        "done_title": "インストール完了",
        "done_desc": "ショートカットを作成しました。デスクトップまたはスタートメニューから起動できます。",
        "done_path": "インストール先：{dir}\n実行ファイル：{exe}",
        "done_launch": "今すぐパッチャーを起動",
        "err_path": "インストール先のパスを正しく入力してください",
        "uninstall_desc": "{dir} 配下のプログラムファイル、デスクトップ・スタートメニューのショートカットを削除し、レジストリのアンインストール情報を除去します。訳文キャッシュは残します。",
        "uninstall_cleaning": "削除中…",
        "uninstall_done": "アンインストールしました。",
        "lang_title": "表示言語",
        "pick_dir_title": "インストール先の選択",
    },
    "ko-KR": {
        "title_install": "{name} 설치",
        "title_uninstall": "{name} 제거",
        "btn_cancel": "취소",
        "btn_next": "다음",
        "btn_back": "뒤로",
        "btn_install": "설치",
        "btn_installing": "설치 중…",
        "btn_done": "완료",
        "btn_browse": "찾아보기",
        "btn_uninstall": "제거",
        "welcome_title": "{name} 설치",
        "welcome_desc": "GitHub Copilot 데스크톱 클라이언트 화면을 선택한 언어로 바꿉니다. 버전 {ver}.",
        "welcome_f1": "원본 프로그램 파일은 변경하지 않고 실행 시 번역을 주입하며 언제든 복원할 수 있습니다.",
        "welcome_f2": "처음 실행 시 설치된 GitHub Copilot을 자동으로 감지합니다.",
        "welcome_f3": "창을 닫아도 트레이에 상주하며 원본 프로그램은 평소처럼 실행됩니다.",
        "welcome_note": "설치 후 설정 → 앱에서 또는 설치 폴더의 제거 프로그램으로 삭제할 수 있습니다.",
        "license_title": "라이선스 계약",
        "license_desc": "계속하기 전에 다음 약관을 읽어 주세요.",
        "license_agree": "위 약관을 읽고 동의합니다",
        "location_title": "설치 위치 선택",
        "location_desc": "본 프로그램, 언어 팩, 제거 프로그램이 이 폴더에 배치됩니다.",
        "location_desktop": "바탕 화면에 바로 가기 만들기",
        "space_need": "약 45 MB 필요",
        "space_free": "약 45 MB 필요. 대상 디스크 여유 공간 {free}",
        "space_low": " (공간 부족)",
        "progress_title": "설치 중",
        "progress_desc": "잠시 기다려 주세요. 설치 완료 후 바로 가기를 자동으로 만듭니다.",
        "progress_prepare": "준비 중…",
        "progress_extract": "파일 풀기  {i}/{total}",
        "progress_shortcut": "바로 가기 만드는 중…",
        "progress_registry": "제거 정보 등록 중…",
        "progress_done": "설치 완료.",
        "fail_prefix": "설치 실패: ",
        "done_title": "설치 완료",
        "done_desc": "바로 가기를 만들었습니다. 바탕 화면이나 시작 메뉴에서 실행하세요.",
        "done_path": "설치 위치: {dir}\n실행 파일: {exe}",
        "done_launch": "지금 패처 실행",
        "err_path": "전체 설치 경로를 입력해 주세요",
        "uninstall_desc": "{dir} 아래 프로그램 파일, 바탕 화면 및 시작 메뉴 바로 가기를 삭제하고 레지스트리의 제거 항목을 정리합니다. 번역 캐시는 유지됩니다.",
        "uninstall_cleaning": "정리 중…",
        "uninstall_done": "제거되었습니다.",
        "lang_title": "언어",
        "pick_dir_title": "설치 위치 선택",
    },
    "ru-RU": {
        "title_install": "Установка {name}",
        "title_uninstall": "Удаление {name}",
        "btn_cancel": "Отмена",
        "btn_next": "Далее",
        "btn_back": "Назад",
        "btn_install": "Установить",
        "btn_installing": "Установка…",
        "btn_done": "Готово",
        "btn_browse": "Обзор",
        "btn_uninstall": "Удалить",
        "welcome_title": "Установка {name}",
        "welcome_desc": "Переводит интерфейс настольного клиента GitHub Copilot на выбранный язык. Версия {ver}.",
        "welcome_f1": "Исходные файлы программы не изменяются; перевод добавляется во время работы и может быть восстановлен в любой момент.",
        "welcome_f2": "При первом запуске автоматически находит установленный GitHub Copilot.",
        "welcome_f3": "После закрытия окна остаётся в трее; исходная программа запускается как обычно.",
        "welcome_note": "Позже можно удалить в «Параметры → Приложения» или запустить деинсталлятор из папки установки.",
        "license_title": "Лицензионное соглашение",
        "license_desc": "Перед продолжением прочитайте следующие условия.",
        "license_agree": "Я прочитал и принимаю условия выше",
        "location_title": "Папка установки",
        "location_desc": "Основная программа, языковые пакеты и деинсталлятор будут помещены в эту папку.",
        "location_desktop": "Создать ярлык на рабочем столе",
        "space_need": "Требуется около 45 МБ",
        "space_free": "Требуется около 45 МБ; свободно на диске {free}",
        "space_low": " (недостаточно места)",
        "progress_title": "Установка",
        "progress_desc": "Подождите, ярлыки создаются автоматически по завершении.",
        "progress_prepare": "Подготовка…",
        "progress_extract": "Распаковка файлов  {i}/{total}",
        "progress_shortcut": "Создание ярлыков…",
        "progress_registry": "Регистрация деинсталлятора…",
        "progress_done": "Установка завершена.",
        "fail_prefix": "Ошибка установки: ",
        "done_title": "Установка завершена",
        "done_desc": "Ярлыки созданы; запуск с рабочего стола или из меню «Пуск».",
        "done_path": "Папка установки: {dir}\nИсполняемый файл: {exe}",
        "done_launch": "Запустить патчер сейчас",
        "err_path": "Укажите полный путь установки",
        "uninstall_desc": "Удаляет файлы программы, ярлыки рабочего стола и меню «Пуск» в {dir} и убирает запись деинсталляции из реестра. Кэш перевода сохраняется.",
        "uninstall_cleaning": "Очистка…",
        "uninstall_done": "Удалено.",
        "lang_title": "Язык",
        "pick_dir_title": "Выбор папки установки",
    },
    "fr-FR": {
        "title_install": "Installation de {name}",
        "title_uninstall": "Désinstallation de {name}",
        "btn_cancel": "Annuler",
        "btn_next": "Suivant",
        "btn_back": "Précédent",
        "btn_install": "Installer",
        "btn_installing": "Installation…",
        "btn_done": "Terminer",
        "btn_browse": "Parcourir",
        "btn_uninstall": "Désinstaller",
        "welcome_title": "Installer {name}",
        "welcome_desc": "Traduit l'interface du client de bureau GitHub Copilot. Version {ver}.",
        "welcome_f1": "Les fichiers du programme d'origine restent intacts ; la traduction est injectée au runtime et peut être restaurée à tout moment.",
        "welcome_f2": "Détecte automatiquement GitHub Copilot installé au premier lancement.",
        "welcome_f3": "Reste dans la barre des tâches après fermeture ; le programme d'origine démarre normalement.",
        "welcome_note": "Vous pourrez désinstaller plus tard dans Paramètres → Applications, ou via le désinstalleur du dossier d'installation.",
        "license_title": "Contrat de licence",
        "license_desc": "Veuillez lire les conditions suivantes avant de continuer.",
        "license_agree": "J'ai lu et j'accepte les conditions ci-dessus",
        "location_title": "Emplacement d'installation",
        "location_desc": "Le programme, les packs de langue et le désinstalleur seront placés dans ce dossier.",
        "location_desktop": "Créer un raccourci sur le bureau",
        "space_need": "Environ 45 Mo nécessaires",
        "space_free": "Environ 45 Mo nécessaires ; {free} libres sur le disque cible",
        "space_low": " (espace insuffisant)",
        "progress_title": "Installation",
        "progress_desc": "Veuillez patienter ; les raccourcis sont créés automatiquement à la fin.",
        "progress_prepare": "Préparation…",
        "progress_extract": "Extraction des fichiers  {i}/{total}",
        "progress_shortcut": "Création des raccourcis…",
        "progress_registry": "Inscription du désinstalleur…",
        "progress_done": "Installation terminée.",
        "fail_prefix": "Échec de l'installation : ",
        "done_title": "Installation terminée",
        "done_desc": "Raccourcis créés ; lancez depuis le bureau ou le menu Démarrer.",
        "done_path": "Emplacement : {dir}\nExécutable : {exe}",
        "done_launch": "Lancer le correcteur maintenant",
        "err_path": "Veuillez saisir un chemin d'installation complet",
        "uninstall_desc": "Supprime les fichiers du programme, les raccourcis du bureau et du menu Démarrer sous {dir}, et retire l'entrée de désinstallation du registre. Le cache de traduction est conservé.",
        "uninstall_cleaning": "Nettoyage…",
        "uninstall_done": "Désinstallé.",
        "lang_title": "Langue",
        "pick_dir_title": "Choisir l'emplacement d'installation",
    },
    "de-DE": {
        "title_install": "Setup {name}",
        "title_uninstall": "{name} deinstallieren",
        "btn_cancel": "Abbrechen",
        "btn_next": "Weiter",
        "btn_back": "Zurück",
        "btn_install": "Installieren",
        "btn_installing": "Installation…",
        "btn_done": "Fertig",
        "btn_browse": "Durchsuchen",
        "btn_uninstall": "Deinstallieren",
        "welcome_title": "{name} installieren",
        "welcome_desc": "Übersetzt die Oberfläche des GitHub Copilot-Desktopclients. Version {ver}.",
        "welcome_f1": "Originalprogrammdateien bleiben unverändert; Übersetzungen werden zur Laufzeit eingebunden und lassen sich jederzeit zurücksetzen.",
        "welcome_f2": "Erkennt installiertes GitHub Copilot beim ersten Start automatisch.",
        "welcome_f3": "Nach dem Schließen bleibt es im Tray; das Originalprogramm startet wie gewohnt.",
        "welcome_note": "Eine Deinstallation ist später unter Einstellungen → Apps oder über das Deinstallationsprogramm im Installationsordner möglich.",
        "license_title": "Lizenzvereinbarung",
        "license_desc": "Bitte lesen Sie vor dem Fortfahren die folgenden Bedingungen.",
        "license_agree": "Ich habe die oben genannten Bedingungen gelesen und stimme zu",
        "location_title": "Installationsort",
        "location_desc": "Hauptprogramm, Sprachpakete und Deinstallationsprogramm werden in diesem Ordner abgelegt.",
        "location_desktop": "Desktop-Verknüpfung erstellen",
        "space_need": "Ca. 45 MB erforderlich",
        "space_free": "Ca. 45 MB erforderlich; {free} frei auf dem Ziellaufwerk",
        "space_low": " (nicht genügend Speicherplatz)",
        "progress_title": "Installation",
        "progress_desc": "Bitte warten; Verknüpfungen werden nach Abschluss automatisch erstellt.",
        "progress_prepare": "Vorbereitung…",
        "progress_extract": "Dateien entpacken  {i}/{total}",
        "progress_shortcut": "Verknüpfungen erstellen…",
        "progress_registry": "Deinstallationsprogramm registrieren…",
        "progress_done": "Installation abgeschlossen.",
        "fail_prefix": "Installation fehlgeschlagen: ",
        "done_title": "Installation abgeschlossen",
        "done_desc": "Verknüpfungen erstellt; Start über Desktop oder Startmenü.",
        "done_path": "Installationsort: {dir}\nAusführbare Datei: {exe}",
        "done_launch": "Patch jetzt starten",
        "err_path": "Bitte geben Sie einen vollständigen Installationspfad an",
        "uninstall_desc": "Löscht Programmdateien, Desktop- und Startmenü-Verknüpfungen unter {dir} und entfernt den Deinstallationseintrag aus der Registrierung. Der Übersetzungs-Cache bleibt erhalten.",
        "uninstall_cleaning": "Bereinigung…",
        "uninstall_done": "Deinstalliert.",
        "lang_title": "Sprache",
        "pick_dir_title": "Installationsort wählen",
    },
    "es-ES": {
        "title_install": "Instalación de {name}",
        "title_uninstall": "Desinstalar {name}",
        "btn_cancel": "Cancelar",
        "btn_next": "Siguiente",
        "btn_back": "Atrás",
        "btn_install": "Instalar",
        "btn_installing": "Instalando…",
        "btn_done": "Finalizar",
        "btn_browse": "Examinar",
        "btn_uninstall": "Desinstalar",
        "welcome_title": "Instalar {name}",
        "welcome_desc": "Traduce la interfaz del cliente de escritorio de GitHub Copilot. Versión {ver}.",
        "welcome_f1": "Los archivos del programa original no se modifican; las traducciones se inyectan en tiempo de ejecución y pueden restaurarse en cualquier momento.",
        "welcome_f2": "Detecta automáticamente el GitHub Copilot instalado en el primer inicio.",
        "welcome_f3": "Al cerrar la ventana permanece en la bandeja; el programa original se abre con normalidad.",
        "welcome_note": "Podrás desinstalarlo después en Configuración → Aplicaciones, o con el desinstalador de la carpeta de instalación.",
        "license_title": "Acuerdo de licencia",
        "license_desc": "Lee los términos siguientes antes de continuar.",
        "license_agree": "He leído y acepto los términos anteriores",
        "location_title": "Ubicación de instalación",
        "location_desc": "El programa, los paquetes de idioma y el desinstalador se colocarán en esta carpeta.",
        "location_desktop": "Crear un acceso directo en el escritorio",
        "space_need": "Se necesitan unos 45 MB",
        "space_free": "Se necesitan unos 45 MB; {free} libres en el disco de destino",
        "space_low": " (espacio insuficiente)",
        "progress_title": "Instalando",
        "progress_desc": "Espere; los accesos directos se crean automáticamente al terminar.",
        "progress_prepare": "Preparando…",
        "progress_extract": "Extrayendo archivos  {i}/{total}",
        "progress_shortcut": "Creando accesos directos…",
        "progress_registry": "Registrando desinstalador…",
        "progress_done": "Instalación completada.",
        "fail_prefix": "Error de instalación: ",
        "done_title": "Instalación completada",
        "done_desc": "Accesos directos creados; abre desde el escritorio o el menú Inicio.",
        "done_path": "Ubicación de instalación: {dir}\nEjecutable: {exe}",
        "done_launch": "Abrir el parcheador ahora",
        "err_path": "Introduzca una ruta de instalación completa",
        "uninstall_desc": "Elimina los archivos del programa, los accesos directos del escritorio y del menú Inicio bajo {dir}, y quita la entrada de desinstalación del registro. Se conserva la caché de traducción.",
        "uninstall_cleaning": "Limpiando…",
        "uninstall_done": "Desinstalado.",
        "lang_title": "Idioma",
        "pick_dir_title": "Elegir ubicación de instalación",
    },
}


def normalize_lang(lang: str) -> str:
    if lang in I18N:
        return lang
    return DEFAULT_LANG


def _lang_state_path() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / APP_ID
    return base / "setup_lang.json"


def load_setup_lang() -> str:
    try:
        import json
        data = json.loads(_lang_state_path().read_text(encoding="utf-8"))
        return normalize_lang(str(data.get("lang", DEFAULT_LANG)))
    except Exception:
        return DEFAULT_LANG


def save_setup_lang(lang: str) -> None:
    try:
        import json
        p = _lang_state_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"lang": normalize_lang(lang)}, ensure_ascii=False),
                     encoding="utf-8")
    except Exception:
        pass


def has_korean(text: str) -> bool:
    return any("\uac00" <= ch <= "\ud7a3" or "\u3131" <= ch <= "\u3163" for ch in text)


def family_for(text: str) -> str:
    return FONT_KO if has_korean(text) else FONT


try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass


# ---------------------------------------------------------------- 资源与工具


def bundle_root() -> Path:
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))


def icon_path() -> Path | None:
    for cand in (bundle_root() / "assets" / "app.ico",
                 Path(__file__).resolve().parent.parent / "assets" / "app.ico"):
        if cand.is_file():
            return cand
    return None


def payload_path() -> Path:
    here = Path(__file__).resolve().parent
    for cand in (bundle_root() / "payload.zip", here / "payload.zip",
                 here.parent / "installer" / "payload.zip"):
        if cand.is_file():
            return cand
    raise FileNotFoundError("安装包缺少 payload.zip")


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{int(n)} B" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def free_space(path: str) -> int:
    try:
        target = Path(path)
        while not target.exists() and target.parent != target:
            target = target.parent
        return shutil.disk_usage(target).free
    except Exception:
        return 0


# ---------------------------------------------------------------- 单实例

_MUTEX_HANDLE = None


def _acquire_mutex(name: str) -> bool:
    """命名互斥体：返回 True 为首实例，False 表示已有实例在运行。"""
    global _MUTEX_HANDLE
    if sys.platform != "win32":
        return True
    k32 = ctypes.windll.kernel32
    k32.CreateMutexW.restype = ctypes.c_void_p
    handle = k32.CreateMutexW(None, False, name)
    if not handle:
        return True
    # ERROR_ALREADY_EXISTS = 183
    if k32.GetLastError() == 183:
        k32.CloseHandle(handle)
        return False
    _MUTEX_HANDLE = handle
    return True


def _another_instance_running(exe_name: str) -> bool:
    """除自身外是否已有同名进程在运行（命名互斥体兜底）。"""
    if sys.platform != "win32" or not exe_name:
        return False
    target = exe_name.lower()
    my_pid = os.getpid()
    # onefile 引导父进程与子进程同名，排除父进程以免误判为另一实例。
    excluded = {my_pid, os.getppid()}
    try:
        r = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split('","')
        if len(parts) < 2:
            continue
        if parts[0].strip('"').lower() != target:
            continue
        try:
            pid = int(parts[1].strip('"'))
        except ValueError:
            continue
        if pid not in excluded:
            return True
    return False


def _bring_window_to_front(title_prefix: str) -> None:
    """按标题前缀还原并置前已有窗口。"""
    if sys.platform != "win32" or not title_prefix:
        return
    u32 = ctypes.windll.user32
    SW_RESTORE = 9
    matches: list[int] = []
    enum_proc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def _enum(hwnd: int, _lparam: int) -> bool:
        if not u32.IsWindowVisible(hwnd):
            return True
        length = u32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        u32.GetWindowTextW(hwnd, buf, length + 1)
        if title_prefix in buf.value:
            matches.append(hwnd)
        return True

    u32.EnumWindows(enum_proc(_enum), 0)
    for hwnd in matches:
        u32.ShowWindow(hwnd, SW_RESTORE)
        u32.SetForegroundWindow(hwnd)


def rounded_photo(w: int, h: int, radius: int, fill: str, ss: int = 4) -> ImageTk.PhotoImage:
    """带抗锯齿的圆角矩形位图（超采样后缩回目标尺寸）。"""
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=radius * ss, fill=fill)
    img = img.resize((w, h), Image.LANCZOS)
    return ImageTk.PhotoImage(img)


def make_shortcut(target_exe: Path, link: Path, workdir: Path) -> None:
    ps = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('{link}');"
        "$s.TargetPath='{t}';$s.WorkingDirectory='{w}';$s.IconLocation='{t},0';$s.Save()"
    ).format(link=str(link), t=str(target_exe), w=str(workdir))
    subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", ps],
                   capture_output=True, creationflags=0x08000000)


def write_registry(install_dir: Path, size_kb: int) -> None:
    uninst = install_dir / UNINST_EXE
    script = f"""
$k='HKCU:\\{REG_KEY}'
New-Item -Path $k -Force | Out-Null
Set-ItemProperty -Path $k -Name DisplayName -Value '{APP_NAME}'
Set-ItemProperty -Path $k -Name DisplayVersion -Value '{APP_VER}'
Set-ItemProperty -Path $k -Name Publisher -Value 'Copilot L10n Patcher'
Set-ItemProperty -Path $k -Name InstallLocation -Value '{install_dir}'
Set-ItemProperty -Path $k -Name DisplayIcon -Value '{install_dir / EXE_NAME}'
Set-ItemProperty -Path $k -Name UninstallString -Value '"{uninst}" --uninstall'
Set-ItemProperty -Path $k -Name QuietUninstallString -Value '"{uninst}" --silent --uninstall'
Set-ItemProperty -Path $k -Name NoModify -Value 1 -Type DWord
Set-ItemProperty -Path $k -Name NoRepair -Value 1 -Type DWord
Set-ItemProperty -Path $k -Name EstimatedSize -Value {size_kb} -Type DWord
"""
    subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", script],
                   capture_output=True, creationflags=0x08000000)


def remove_registry() -> None:
    subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
                    f"Remove-Item -Path 'HKCU:\\{REG_KEY}' -Recurse -Force -ErrorAction SilentlyContinue"],
                   capture_output=True, creationflags=0x08000000)


def start_menu_dir() -> Path:
    return Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs"


# ---------------------------------------------------------------- 控件


class RoundButton(tk.Canvas):
    """圆角按钮：位图底板 + 文字，悬停变色。"""

    def __init__(self, master, text, command, *, primary=True, width=88, height=32,
                 radius=16, font_size=9, k=1.0):
        self._cw, self._ch = int(round(width * k)), int(round(height * k))
        super().__init__(master, width=self._cw, height=self._ch, bg=BG,
                         highlightthickness=0, bd=0, cursor="hand2")
        self._text = text
        self._cmd = command
        self._primary = primary
        self._radius = min(int(round(radius * k)), self._ch // 2)
        self._enabled = True
        self.font_size = font_size
        self._font = tkfont.Font(family=family_for(text), size=font_size)
        self._img = None
        self._draw()
        self.bind("<Button-1>", lambda e: self._enabled and self._cmd())
        self.bind("<Enter>", lambda e: self._enabled and self._draw(hover=True))
        self.bind("<Leave>", lambda e: self._draw())

    def _draw(self, hover=False):
        self.delete("all")
        if not self._enabled:
            bg, fg = DISABLED, "#9b9b9b"
        elif self._primary:
            bg, fg = (PRIMARY_HOVER if hover else PRIMARY), "#ffffff"
        else:
            bg, fg = (GHOST_HOVER if hover else GHOST), INK
        self._img = rounded_photo(self._cw, self._ch, self._radius, bg)
        self.create_image(0, 0, image=self._img, anchor="nw")
        self.create_text(self._cw / 2, self._ch / 2, text=self._text, fill=fg,
                         font=self._font)

    def configure_text(self, text):
        self._text = text
        self._font = tkfont.Font(family=family_for(text), size=self.font_size)
        self._draw()

    def set_enabled(self, flag: bool):
        self._enabled = bool(flag)
        self.configure(cursor="hand2" if flag else "arrow")
        self._draw()


class CheckRow(tk.Canvas):
    """自绘勾选项：圆角方框 + 对勾，整行可点。"""

    def __init__(self, master, text, variable, *, k=1.0, font_size=10, width=320):
        self.box = int(round(16 * k))
        self.k = k
        self.font_size = font_size
        self._font = tkfont.Font(family=family_for(text), size=font_size)
        h = int(round(22 * k))
        super().__init__(master, width=int(round(width * k)), height=h, bg=BG,
                         highlightthickness=0, bd=0, cursor="hand2")
        self._text = text
        self.var = variable
        self._ch = h
        self.bind("<Button-1>", self._toggle)
        self.bind("<Enter>", lambda e: self.configure(bg=BG))
        self.var.trace_add("write", lambda *a: self._draw())
        self._draw()

    def set_text(self, text: str) -> None:
        self._text = text
        self._font = tkfont.Font(family=family_for(text), size=self.font_size)
        self._draw()

    def _toggle(self, _evt=None):
        self.var.set(not self.var.get())
        self._draw()
        cb = getattr(self, "on_change", None)
        if cb:
            cb()

    def _draw(self):
        self.delete("all")
        y = self._ch / 2
        x0 = 1
        r = int(round(4 * self.k))
        on = bool(self.var.get())
        if on:
            self.create_image(x0, y - self.box / 2, anchor="nw",
                              image=rounded_photo(self.box, self.box, r, PRIMARY))
            pad = self.box * 0.28
            self.create_line(x0 + pad, y, x0 + self.box * 0.44, y + self.box * 0.22,
                             x0 + self.box - pad, y - self.box * 0.24,
                             fill="#ffffff", width=max(1, int(round(1.6 * self.k))),
                             capstyle="round", joinstyle="round")
        else:
            self.create_image(x0, y - self.box / 2, anchor="nw",
                              image=rounded_photo(self.box, self.box, r, "#ffffff"))
            # 描边
            self.create_rectangle(x0 + 0.5, y - self.box / 2 + 0.5,
                                  x0 + self.box - 0.5, y + self.box / 2 - 0.5,
                                  outline="#c4c4c4", width=1)
        self.create_text(x0 + self.box + int(round(8 * self.k)), y, anchor="w",
                         text=self._text, fill=INK, font=self._font)


# ---------------------------------------------------------------- 安装器主窗口


class SetupApp(tk.Tk):
    PAGES = ("welcome", "license", "location", "progress", "done")
    DESIGN_W, DESIGN_H = 560, 344

    def __init__(self, silent: bool = False):
        super().__init__()
        self.k = max(1.0, self.winfo_fpixels("1i") / 96.0)
        try:
            self.tk.call("tk", "scaling", self.winfo_fpixels("1i") / 72.0)
        except tk.TclError:
            pass
        self.silent = silent
        self.lang = normalize_lang(load_setup_lang())
        self._popup = None
        self._refs: dict[str, object] = {}
        self.title(self.t("title_install", name=APP_NAME))
        self.configure(bg=BG)
        W, H = self.P(self.DESIGN_W), self.P(self.DESIGN_H)
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        ico = icon_path()
        if ico:
            try:
                self.iconbitmap(str(ico))
            except tk.TclError:
                pass
        self.update_idletasks()
        x = (self.winfo_screenwidth() - W) // 2
        y = max(0, (self.winfo_screenheight() - H) // 2 - self.P(30))
        self.geometry(f"{W}x{H}+{x}+{y}")

        self.install_dir = tk.StringVar(
            value=DEFAULT_DIR if Path("D:/").exists()
            else str(Path(os.environ.get("LOCALAPPDATA", ".")) / APP_ID))
        self.agree = tk.BooleanVar(value=False)
        self.run_after = tk.BooleanVar(value=not silent)
        self.create_desktop = tk.BooleanVar(value=True)
        self.page_index = 0
        self.installing = False
        self.target = Path(self.install_dir.get())

        self._build()
        self.show_page("welcome")

    def P(self, v: float) -> int:
        return int(round(v * self.k))

    def t(self, key: str, **kw) -> str:
        raw = I18N[self.lang].get(key) or I18N[DEFAULT_LANG].get(key, key)
        return raw.format(**kw) if kw else raw

    def _font(self, text: str, size: int, bold: bool = False) -> tuple:
        return (family_for(text), size, "bold" if bold else "normal")

    def _lang_native(self) -> str:
        return next((l["native"] for l in UI_LANGUAGES if l["id"] == self.lang), self.lang)

    def _close_popup(self) -> None:
        if self._popup is not None:
            try:
                self._popup.destroy()
            except tk.TclError:
                pass
            self._popup = None

    def _render_panel(self, popup: tk.Canvas, w: int, h: int) -> None:
        scale = 3
        img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, w * scale - 1, h * scale - 1], radius=14 * scale,
                             fill=BG, outline=LINE, width=scale)
        img = img.resize((w, h), Image.LANCZOS)
        popup.delete("panel")
        popup.create_image(0, 0, anchor="nw", image=ImageTk.PhotoImage(img), tags="panel")
        popup.tag_lower("panel")

    def _layout_popup(self) -> None:
        popup = self._popup
        if popup is None:
            return
        popup.update_idletasks()
        body = popup.winfo_children()[0] if popup.winfo_children() else None
        children = body.winfo_children() if body else []
        inner_h = sum(c.winfo_reqheight() for c in children)
        inner_w = max((c.winfo_reqwidth() for c in children), default=0)
        anchor = self.lang_btn
        pw = max(inner_w + 24, anchor.winfo_width())
        ph = inner_h + 28
        mx = self.body.winfo_rootx()
        my = self.body.winfo_rooty()
        right = anchor.winfo_rootx() + anchor.winfo_width()
        x = right - pw - mx
        y = anchor.winfo_rooty() + anchor.winfo_height() + 6 - my
        # 空间不足时翻到按钮上方，仍不足则贴边收敛，避免弹层被窗口裁切。
        gap = 6
        ph_win = self.body.winfo_height()
        pw_win = self.body.winfo_width()
        if y + ph > ph_win - gap:
            up_y = anchor.winfo_rooty() - ph - gap - my
            y = up_y if up_y >= gap else max(gap, ph_win - ph - gap)
        x = min(max(gap, x), max(gap, pw_win - pw - gap))
        popup.configure(width=pw, height=ph)
        self._render_panel(popup, pw, ph)
        popup.place(x=x, y=y, width=pw, height=ph)

    def _toggle_lang_popup(self) -> None:
        if self._popup is not None and self._popup.winfo_ismapped():
            self._close_popup()
            return
        self._close_popup()
        popup = tk.Canvas(self.body, bg=BG, highlightthickness=0, bd=0)
        body = tk.Frame(popup, bg=BG)
        body.pack(fill=tk.BOTH, padx=12, pady=10)
        popup.place_forget()
        self._popup = popup
        for lang in UI_LANGUAGES:
            lid = lang["id"]
            row = tk.Frame(body, bg=BG, cursor="hand2")
            row.pack(fill=tk.X, pady=1)
            selected = lid == self.lang
            dot = tk.Canvas(row, width=14, height=14, bg=BG, highlightthickness=0)
            dot.pack(side=tk.LEFT, padx=(4, 10))
            if selected:
                dot.create_oval(1, 1, 13, 13, fill=PRIMARY, outline=PRIMARY)
            else:
                dot.create_oval(1, 1, 13, 13, fill=BG, outline=SUB)
            label = tk.Label(row, text=lang["native"], bg=BG,
                             fg=INK if selected else SUB,
                             font=self._font(lang["native"], 10, selected),
                             cursor="hand2")
            label.pack(side=tk.LEFT, anchor=tk.W)

            def _pick(_evt, b=lid) -> None:
                self._set_lang(b)

            for widget in (row, dot, label):
                widget.bind("<Button-1>", _pick)
        self._layout_popup()

    def _set_lang(self, lid: str) -> None:
        self.lang = normalize_lang(lid)
        save_setup_lang(self.lang)
        self._close_popup()
        self._apply_texts()

    def _apply_texts(self) -> None:
        self.title(self.t("title_install", name=APP_NAME))
        self.lang_btn.configure_text(self._lang_native())
        title_keys = {"welcome": "welcome_title", "license": "license_title",
                      "location": "location_title", "progress": "progress_title",
                      "done": "done_title"}
        desc_keys = {"welcome": "welcome_desc", "license": "license_desc",
                     "location": "location_desc", "progress": "progress_desc",
                     "done": "done_desc"}
        for store in self.PAGES:
            tl = self._refs.get(store + ".title")
            if tl is not None:
                ttext = self.t(title_keys[store], name=APP_NAME)
                tl.configure(text=ttext, font=self._font(ttext, 14, True))
            dl = self._refs.get(store + ".desc")
            if dl is not None:
                dtext = self.t(desc_keys[store], ver=APP_VER)
                dl.configure(text=dtext, font=self._font(dtext, 9))
        for ref_key, tkey in (("welcome.f1", "welcome_f1"), ("welcome.f2", "welcome_f2"),
                              ("welcome.f3", "welcome_f3"), ("welcome.note", "welcome_note")):
            lab = self._refs.get(ref_key)
            if lab is not None:
                fsize = 8 if ref_key == "welcome.note" else 9
                ltext = self.t(tkey)
                lab.configure(text=ltext, font=self._font(ltext, fsize))
        for ref_key, tkey in (("license.agree", "license_agree"),
                              ("location.desktop", "location_desktop"),
                              ("done.launch", "done_launch")):
            chk = self._refs.get(ref_key)
            if chk is not None:
                chk.set_text(self.t(tkey))
        browse = self._refs.get("location.browse")
        if browse is not None:
            browse.configure_text(self.t("btn_browse"))
        plab = self._refs.get("progress.label")
        if plab is not None:
            ptext = self.t("progress_prepare")
            plab.configure(text=ptext, font=self._font(ptext, 8))
        self._refresh_license_text()
        self._update_space()
        self._refresh_buttons()

    def _load_logo(self, size: int):
        for cand in (bundle_root() / "assets" / "app_icon.png",
                     Path(__file__).resolve().parent.parent / "assets" / "app_icon.png"):
            if cand.is_file():
                try:
                    img = Image.open(cand).convert("RGBA").resize((size, size), Image.LANCZOS)
                    self._logo = ImageTk.PhotoImage(img)
                    return self._logo
                except Exception:
                    return None
        return None

    # ---------------------------------------------------------- 骨架
    def _build(self):
        header = tk.Frame(self, bg=BG, height=self.P(52))
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=BG)
        left.pack(side="left", padx=self.P(22), pady=self.P(12))
        logo = self._load_logo(int(round(20 * self.k)))
        if logo is not None:
            tk.Label(left, image=logo, bg=BG).pack(side="left", padx=(0, self.P(8)))
        tk.Label(left, text=APP_NAME, fg=INK, bg=BG,
                 font=(FONT, 10, "bold")).pack(side="left")
        tk.Label(left, text=f"v{APP_VER}", fg=FAINT, bg=BG,
                 font=(FONT, 8)).pack(side="left", padx=(self.P(6), 0), pady=(self.P(2), 0))

        self.lang_btn = RoundButton(header, self._lang_native(),
                                    self._toggle_lang_popup, primary=False,
                                    width=92, height=30, k=self.k, font_size=9)
        self.lang_btn.pack(side="right", padx=self.P(16), pady=self.P(11))

        tk.Frame(self, bg=LINE, height=1).pack(fill="x")
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True)

        tk.Frame(self, bg=LINE, height=1).pack(fill="x", side="bottom")
        footer = tk.Frame(self, bg=BG, height=self.P(54))
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        self.footer = footer

        self.btn_cancel = RoundButton(footer, self.t("btn_cancel"), self.on_close, primary=False,
                                      width=62, height=30, k=self.k, font_size=9)
        self.btn_cancel.pack(side="left", padx=self.P(22), pady=self.P(12))
        self.btn_next = RoundButton(footer, self.t("btn_next"), self.on_next, width=96, height=30,
                                    k=self.k, font_size=9)
        self.btn_next.pack(side="right", padx=self.P(22), pady=self.P(12))
        self.btn_back = RoundButton(footer, self.t("btn_back"), self.on_back, primary=False,
                                    width=62, height=30, k=self.k, font_size=9)
        self.btn_back.pack(side="right", padx=(0, self.P(8)), pady=self.P(12))
        self.hint = tk.Label(footer, text="", fg="#8a1f1f", bg=BG, font=(FONT, 8))
        self.hint.pack(side="right", padx=self.P(8))

        self.pages = {}
        for name in self.PAGES:
            frame = tk.Frame(self.body, bg=BG)
            self.pages[name] = frame
        self._build_welcome()
        self._build_license()
        self._build_location()
        self._build_progress()
        self._build_done()

    def _title_block(self, parent, tkey, dkey, store):
        ttext = self.t(tkey, name=APP_NAME)
        tl = tk.Label(parent, text=ttext, fg=INK, bg=BG,
                      font=self._font(ttext, 14, True))
        tl.pack(anchor="w", padx=self.P(30), pady=(self.P(20), self.P(4)))
        dl = None
        if dkey:
            dtext = self.t(dkey, ver=APP_VER)
            dl = tk.Label(parent, text=dtext, fg=SUB, bg=BG, font=self._font(dtext, 9),
                          justify="left", wraplength=self.P(500))
            dl.pack(anchor="w", padx=self.P(30))
        self._refs[store + ".title"] = tl
        self._refs[store + ".desc"] = dl

    # ---------------------------------------------------------- 各页
    def _build_welcome(self):
        f = self.pages["welcome"]
        self._title_block(f, "welcome_title", "welcome_desc", "welcome")
        box = tk.Frame(f, bg=PANEL)
        box.pack(fill="x", padx=self.P(30), pady=self.P(14))
        feat_keys = ("welcome_f1", "welcome_f2", "welcome_f3")
        for idx, key in enumerate(feat_keys):
            row = tk.Frame(box, bg=PANEL)
            row.pack(anchor="w", fill="x", padx=self.P(14), pady=self.P(4))
            tk.Label(row, text="·", fg=FAINT, bg=PANEL, font=(FONT, 9)).pack(side="left",
                                                                             padx=(0, self.P(6)))
            lab = tk.Label(row, text=self.t(key), fg=INK, bg=PANEL,
                           font=self._font(self.t(key), 9), justify="left",
                           wraplength=self.P(420))
            lab.pack(side="left")
            self._refs[f"welcome.f{idx + 1}"] = lab
        note = tk.Label(f, text=self.t("welcome_note"), fg=FAINT, bg=BG,
                        font=self._font(self.t("welcome_note"), 8), anchor="w",
                        wraplength=self.P(500), justify="left")
        note.pack(anchor="w", padx=self.P(30), pady=(0, 6))
        self._refs["welcome.note"] = note

    def _build_license(self):
        f = self.pages["license"]
        self._title_block(f, "license_title", "license_desc", "license")
        wrap = tk.Frame(f, bg=LINE, padx=1, pady=1)
        wrap.pack(fill="x", padx=self.P(30), pady=(self.P(10), self.P(6)))
        text = tk.Text(wrap, bg=BG, fg=SUB, font=(FONT, 8), bd=0, wrap="word",
                       padx=self.P(12), pady=0, height=9,
                       spacing1=4, spacing2=2, spacing3=4, insertwidth=0,
                       highlightthickness=0)
        text.pack(side="left", fill="both", expand=True)
        sb = tk.Scrollbar(wrap, command=text.yview, width=self.P(8), bd=0,
                          troughcolor=BG, activebackground=LINE, bg="#d8d8d8")
        sb.pack(side="right", fill="y")
        text.configure(yscrollcommand=sb.set)
        self._refs["license.text"] = text
        self._refresh_license_text()
        # 滚动区底部遮一条与底色相同的窄带，遮掉被裁切的那半行文字
        fade = tk.Frame(wrap, bg=BG, height=max(6, self.P(9)))
        fade.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0)
        chk = CheckRow(f, self.t("license_agree"), self.agree, k=self.k, width=300)
        chk.on_change = self._refresh_buttons
        chk.pack(anchor="w", padx=self.P(28), pady=(0, self.P(8)))
        self._refs["license.agree"] = chk

    def _refresh_license_text(self) -> None:
        text = self._refs.get("license.text")
        if text is None:
            return
        body = LICENSE_TEXT if self.lang == "zh-CN" else LICENSE_EN
        text.configure(state="normal")
        text.delete("1.0", "end")
        text.insert("1.0", "\n" + body + "\n\n")
        text.configure(state="disabled")
        text.see("1.0")

    def _build_location(self):
        f = self.pages["location"]
        self._title_block(f, "location_title", "location_desc", "location")
        row = tk.Frame(f, bg=BG)
        row.pack(fill="x", padx=self.P(30), pady=(self.P(16), 0))
        entry_wrap = tk.Frame(row, bg=LINE, padx=1, pady=1)
        entry_wrap.pack(side="left", fill="x", expand=True)
        self.entry = tk.Entry(entry_wrap, textvariable=self.install_dir, bd=0, relief="flat",
                              bg=BG, fg=INK, font=(FONT, 9), insertbackground=INK)
        self.entry.pack(fill="x", padx=self.P(10), ipady=self.P(7))
        browse = RoundButton(row, self.t("btn_browse"), self.pick_dir, primary=False,
                             width=82, height=30, k=self.k, font_size=9)
        browse.pack(side="left", padx=(self.P(8), 0))
        self._refs["location.browse"] = browse
        self.space_label = tk.Label(f, text="", fg=FAINT, bg=BG, font=(FONT, 8))
        self.space_label.pack(anchor="w", padx=self.P(30), pady=(self.P(8), 0))
        self._refs["location.space"] = self.space_label
        chk = CheckRow(f, self.t("location_desktop"), self.create_desktop, k=self.k, width=300)
        chk.pack(anchor="w", padx=self.P(28), pady=(self.P(12), 0))
        self._refs["location.desktop"] = chk
        self.install_dir.trace_add("write", lambda *_: self._update_space())

    def _build_progress(self):
        f = self.pages["progress"]
        self._title_block(f, "progress_title", "progress_desc", "progress")
        bar_w = self.P(500)
        self.bar = tk.Canvas(f, width=bar_w, height=self.P(6), bg=BG,
                             highlightthickness=0, bd=0)
        self.bar.pack(anchor="w", padx=self.P(30), pady=(self.P(24), 0))
        self.bar.create_image(0, 0, anchor="nw",
                              image=rounded_photo(bar_w, self.P(6), self.P(3), "#ededed"))
        self.bar_fill = self.bar.create_rectangle(0, 0, 0, self.P(6), fill=PRIMARY, outline="")
        self.bar_w = bar_w
        self.progress_label = tk.Label(f, text=self.t("progress_prepare"), fg=SUB, bg=BG,
                                       font=(FONT, 8), anchor="w", justify="left",
                                       wraplength=self.P(500))
        self.progress_label.pack(anchor="w", padx=self.P(30), pady=(self.P(10), 0))
        self._refs["progress.label"] = self.progress_label

    def _build_done(self):
        f = self.pages["done"]
        self._title_block(f, "done_title", "done_desc", "done")
        box = tk.Frame(f, bg=PANEL)
        box.pack(fill="x", padx=self.P(30), pady=self.P(14))
        self.done_dir = tk.Label(box, text="", fg=INK, bg=PANEL, font=(FONT, 8),
                                 anchor="w", justify="left", wraplength=self.P(460))
        self.done_dir.pack(anchor="w", padx=self.P(14), pady=self.P(10))
        self._refs["done.path"] = self.done_dir
        chk = CheckRow(f, self.t("done_launch"), self.run_after, k=self.k, width=300)
        chk.pack(anchor="w", padx=self.P(28))
        self._refs["done.launch"] = chk

    # ---------------------------------------------------------- 页面切换
    def show_page(self, name):
        for frame in self.pages.values():
            frame.pack_forget()
        self.pages[name].pack(fill="both", expand=True)
        self.page_index = self.PAGES.index(name)
        if name == "location":
            self._update_space()
        self._refresh_buttons()
        self.after(1, self._fit_height)

    def _fit_height(self):
        """按当前页内容收紧窗口高度，避免大片空白。"""
        self.update_idletasks()
        need = self.pages[self.PAGES[self.page_index]].winfo_reqheight()
        W = self.P(self.DESIGN_W)
        H = int(self.P(52) + need + self.P(54) + 6)
        H = max(H, self.P(300))
        if abs(self.winfo_height() - H) > 2:
            self.geometry(f"{W}x{H}+{self.winfo_x()}+{self.winfo_y()}")

    def _refresh_buttons(self):
        name = self.PAGES[self.page_index]
        next_key = {
            "welcome": "btn_next",
            "license": "btn_next",
            "location": "btn_install",
            "progress": "btn_installing",
            "done": "btn_done",
        }[name]
        primary = name != "progress"
        show_back = name in ("license", "location")
        self.btn_next.configure_text(self.t(next_key))
        self.btn_next.set_enabled(primary)
        self.btn_cancel.configure_text(self.t("btn_cancel"))
        self.btn_back.configure_text(self.t("btn_back"))
        if show_back:
            self.btn_back.pack(side="right", padx=(0, self.P(8)), pady=self.P(12))
        else:
            self.btn_back.pack_forget()
        if name == "license":
            self.btn_next.set_enabled(self.agree.get())
        if name == "progress":
            self.btn_cancel.pack_forget()
        else:
            self.btn_cancel.pack(side="left", padx=(self.P(22), self.P(8)), pady=self.P(12))

    # ---------------------------------------------------------- 交互
    def pick_dir(self):
        chosen = filedialog.askdirectory(initialdir=str(Path(self.install_dir.get()).parent),
                                         title=self.t("pick_dir_title"), mustexist=False)
        if chosen:
            self.install_dir.set(str(Path(chosen) / APP_ID))

    def _update_space(self):
        need = 45 * 1024 * 1024
        free = free_space(self.install_dir.get())
        if free:
            ok = free > need
            text = self.t("space_free", free=human(free)) + ("" if ok else self.t("space_low"))
            fg = FAINT if ok else "#8a1f1f"
        else:
            text = self.t("space_need")
            fg = FAINT
        self.space_label.configure(text=text, fg=fg, font=self._font(text, 8))

    def on_next(self):
        name = self.PAGES[self.page_index]
        if name == "welcome":
            self.show_page("license")
        elif name == "license":
            self.show_page("location")
        elif name == "location":
            self.start_install()
        elif name == "done":
            self.finish()

    def on_back(self):
        name = self.PAGES[self.page_index]
        if name == "license":
            self.show_page("welcome")
        elif name == "location":
            self.show_page("license")

    def on_close(self):
        if self.installing:
            return
        self.destroy()

    # ---------------------------------------------------------- 安装
    def start_install(self):
        target = Path(self.install_dir.get().strip().strip('"'))
        if not target.is_absolute() or len(str(target)) < 4:
            self.hint.configure(text=self.t("err_path"))
            return
        self.hint.configure(text="")
        self.target = target
        self.show_page("progress")
        self.installing = True
        threading.Thread(target=self._install_worker, daemon=True).start()

    def _set_progress(self, ratio, text):
        ratio = max(0.0, min(1.0, ratio))
        self.bar.coords(self.bar_fill, 0, 0, self.bar_w * ratio, self.P(6))
        self.progress_label.configure(text=text)

    def _install_worker(self):
        try:
            target = self.target
            if target.exists() and any(target.iterdir()):
                if (target / EXE_NAME).exists():
                    shutil.rmtree(target, ignore_errors=True)
                else:
                    for child in target.iterdir():
                        if child.is_dir():
                            shutil.rmtree(child, ignore_errors=True)
                        else:
                            child.unlink(missing_ok=True)
            target.mkdir(parents=True, exist_ok=True)

            with zipfile.ZipFile(payload_path()) as zf:
                infos = zf.infolist()
                total = len(infos)
                for i, info in enumerate(infos, 1):
                    zf.extract(info, target)
                    if i % 6 == 0 or i == total:
                        self.after(0, self._set_progress, i / total * 0.86,
                                   self.t("progress_extract", i=i, total=total))

            self.after(0, self._set_progress, 0.88, self.t("progress_shortcut"))
            exe = target / EXE_NAME
            if exe.exists():
                if self.create_desktop.get():
                    desktop = Path(os.environ["USERPROFILE"]) / "Desktop"
                    if desktop.exists():
                        make_shortcut(exe, desktop / f"{APP_NAME}.lnk", target)
                sm = start_menu_dir()
                sm.mkdir(parents=True, exist_ok=True)
                make_shortcut(exe, sm / f"{APP_NAME}.lnk", target)

            self.after(0, self._set_progress, 0.94, self.t("progress_registry"))
            uninst = target / UNINST_EXE
            try:
                if getattr(sys, "frozen", False):
                    shutil.copy2(sys.executable, uninst)
                else:
                    shutil.copy2(Path(__file__).resolve(), uninst)
            except Exception:
                pass
            size_kb = int(sum(f.stat().st_size for f in target.rglob("*") if f.is_file()) / 1024)
            write_registry(target, size_kb)

            self.after(0, self._set_progress, 1.0, self.t("progress_done"))
            self.after(0, self._install_done)
        except Exception as exc:
            self.installing = False
            msg = str(exc)
            self.after(0, lambda: self._fail(msg))

    def _install_done(self):
        self.installing = False
        self.done_dir.configure(
            text=self.t("done_path", dir=self.target, exe=self.target / EXE_NAME))
        self.show_page("done")
        if getattr(self, "auto", False):
            self.after(400, self.finish)

    def _fail(self, msg):
        self.installing = False
        self.progress_label.configure(text=self.t("fail_prefix") + msg, fg="#8a1f1f")

    def finish(self):
        if self.run_after.get():
            exe = self.target / EXE_NAME
            if exe.exists():
                try:
                    subprocess.Popen([str(exe)], cwd=str(self.target), creationflags=0x00000008)
                except Exception:
                    pass
        self.destroy()


# ---------------------------------------------------------------- 卸载


class UninstallApp(tk.Tk):
    DESIGN_W, DESIGN_H = 510, 240

    def __init__(self, silent: bool = False):
        super().__init__()
        self.k = max(1.0, self.winfo_fpixels("1i") / 96.0)
        self.silent = silent
        self.lang = normalize_lang(load_setup_lang())
        self._popup = None
        self.title(self.t("title_uninstall", name=APP_NAME))
        self.configure(bg=BG)
        W, H = self.P(self.DESIGN_W), self.P(self.DESIGN_H)
        self.resizable(False, False)
        ico = icon_path()
        if ico:
            try:
                self.iconbitmap(str(ico))
            except tk.TclError:
                pass
        self.update_idletasks()
        x = (self.winfo_screenwidth() - W) // 2
        y = max(0, (self.winfo_screenheight() - H) // 2 - self.P(30))
        self.geometry(f"{W}x{H}+{x}+{y}")
        self.install_dir = Path(sys.executable).parent if getattr(sys, "frozen", False) \
            else Path(__file__).resolve().parent

        head = tk.Frame(self, bg=BG)
        head.pack(anchor="w", fill="x", padx=self.P(26), pady=(self.P(20), 0))
        tk.Label(head, text="◉", fg=INK, bg=BG, font=("Segoe UI Symbol", 11)).pack(side="left",
                                                                                padx=(0, self.P(8)))
        htext = self.t("title_uninstall", name=APP_NAME)
        self.head_title = tk.Label(head, text=htext, fg=INK, bg=BG,
                                   font=self._font(htext, 14, True),
                                   justify="left", wraplength=self.P(320))
        self.head_title.pack(side="left", anchor="w")
        self.lang_btn = RoundButton(head, self._lang_native(), self._toggle_lang_popup,
                                    primary=False, width=88, height=30, k=self.k, font_size=9)
        self.lang_btn.pack(side="right")

        dtext = self.t("uninstall_desc", dir=self.install_dir)
        self.desc = tk.Label(self, text=dtext, fg=SUB, bg=BG, font=self._font(dtext, 9),
                             justify="left", wraplength=self.P(450))
        self.desc.pack(anchor="w", padx=self.P(26), pady=(self.P(8), 0))
        self.status = tk.Label(self, text="", fg=FAINT, bg=BG, font=(FONT, 8), anchor="w")
        self.status.pack(anchor="w", padx=self.P(26), pady=(self.P(10), 0))

        row = tk.Frame(self, bg=BG)
        row.pack(side="bottom", fill="x", padx=self.P(22), pady=self.P(14))
        self.btn_cancel = RoundButton(row, self.t("btn_cancel"), self.destroy, primary=False,
                                      width=62, height=30, k=self.k)
        self.btn_cancel.pack(side="left")
        self.go = RoundButton(row, self.t("btn_uninstall"), self.do_uninstall,
                              width=110, height=30, k=self.k)
        self.go.pack(side="right")
        if silent:
            self.after(300, self.do_uninstall)

    def P(self, v: float) -> int:
        return int(round(v * self.k))

    def t(self, key: str, **kw) -> str:
        raw = I18N[self.lang].get(key) or I18N[DEFAULT_LANG].get(key, key)
        return raw.format(**kw) if kw else raw

    def _font(self, text: str, size: int, bold: bool = False) -> tuple:
        return (family_for(text), size, "bold" if bold else "normal")

    def _lang_native(self) -> str:
        return next((l["native"] for l in UI_LANGUAGES if l["id"] == self.lang), self.lang)

    def _close_popup(self) -> None:
        if self._popup is not None:
            try:
                self._popup.destroy()
            except tk.TclError:
                pass
            self._popup = None

    def _render_panel(self, popup: tk.Canvas, w: int, h: int) -> None:
        scale = 3
        img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, w * scale - 1, h * scale - 1], radius=14 * scale,
                             fill=BG, outline=LINE, width=scale)
        img = img.resize((w, h), Image.LANCZOS)
        popup.delete("panel")
        popup.create_image(0, 0, anchor="nw", image=ImageTk.PhotoImage(img), tags="panel")
        popup.tag_lower("panel")

    def _layout_popup(self) -> None:
        popup = self._popup
        if popup is None:
            return
        popup.update_idletasks()
        body = popup.winfo_children()[0] if popup.winfo_children() else None
        children = body.winfo_children() if body else []
        inner_h = sum(c.winfo_reqheight() for c in children)
        inner_w = max((c.winfo_reqwidth() for c in children), default=0)
        anchor = self.lang_btn
        pw = max(inner_w + 24, anchor.winfo_width())
        ph = inner_h + 28
        mx = self.winfo_rootx()
        my = self.winfo_rooty()
        right = anchor.winfo_rootx() + anchor.winfo_width()
        x = right - pw - mx
        y = anchor.winfo_rooty() + anchor.winfo_height() + 6 - my
        gap = 6
        ph_win = self.winfo_height()
        pw_win = self.winfo_width()
        if y + ph > ph_win - gap:
            up_y = anchor.winfo_rooty() - ph - gap - my
            y = up_y if up_y >= gap else max(gap, ph_win - ph - gap)
        x = min(max(gap, x), max(gap, pw_win - pw - gap))
        popup.configure(width=pw, height=ph)
        self._render_panel(popup, pw, ph)
        popup.place(x=x, y=y, width=pw, height=ph)

    def _toggle_lang_popup(self) -> None:
        if self._popup is not None and self._popup.winfo_ismapped():
            self._close_popup()
            return
        self._close_popup()
        popup = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        body = tk.Frame(popup, bg=BG)
        body.pack(fill=tk.BOTH, padx=12, pady=10)
        popup.place_forget()
        self._popup = popup
        for lang in UI_LANGUAGES:
            lid = lang["id"]
            row = tk.Frame(body, bg=BG, cursor="hand2")
            row.pack(fill=tk.X, pady=1)
            selected = lid == self.lang
            dot = tk.Canvas(row, width=14, height=14, bg=BG, highlightthickness=0)
            dot.pack(side=tk.LEFT, padx=(4, 10))
            if selected:
                dot.create_oval(1, 1, 13, 13, fill=PRIMARY, outline=PRIMARY)
            else:
                dot.create_oval(1, 1, 13, 13, fill=BG, outline=SUB)
            label = tk.Label(row, text=lang["native"], bg=BG,
                             fg=INK if selected else SUB,
                             font=self._font(lang["native"], 10, selected),
                             cursor="hand2")
            label.pack(side=tk.LEFT, anchor=tk.W)

            def _pick(_evt, b=lid) -> None:
                self._set_lang(b)

            for widget in (row, dot, label):
                widget.bind("<Button-1>", _pick)
        self._layout_popup()

    def _set_lang(self, lid: str) -> None:
        self.lang = normalize_lang(lid)
        save_setup_lang(self.lang)
        self._close_popup()
        self._apply_texts()

    def _apply_texts(self) -> None:
        self.title(self.t("title_uninstall", name=APP_NAME))
        self.lang_btn.configure_text(self._lang_native())
        htext = self.t("title_uninstall", name=APP_NAME)
        self.head_title.configure(text=htext, font=self._font(htext, 14, True))
        dtext = self.t("uninstall_desc", dir=self.install_dir)
        self.desc.configure(text=dtext, font=self._font(dtext, 9))
        self.btn_cancel.configure_text(self.t("btn_cancel"))
        self.go.configure_text(self.t("btn_uninstall"))

    def do_uninstall(self):
        self.go.set_enabled(False)
        self.status.configure(text=self.t("uninstall_cleaning"))
        self.update_idletasks()
        target = self.install_dir
        for lnk in (Path(os.environ.get("USERPROFILE", "")) / "Desktop" / f"{APP_NAME}.lnk",
                    start_menu_dir() / f"{APP_NAME}.lnk"):
            try:
                lnk.unlink(missing_ok=True)
            except Exception:
                pass
        remove_registry()
        # 卸载程序自身就在安装目录里，无法自我删除：先复制到临时目录，再由副本清空安装目录
        try:
            me = Path(sys.executable) if getattr(sys, "frozen", False) else Path(__file__).resolve()
            tmp = Path(tempfile.gettempdir()) / f"_l10n_purge_{os.getpid()}.exe"
            shutil.copy2(me, tmp)
            subprocess.Popen([str(tmp), "--uninstall", "--silent", "--purge", f"--dir={target}"],
                             creationflags=0x08000000)
        except Exception:
            shutil.rmtree(target, ignore_errors=True)
        self.status.configure(text=self.t("uninstall_done"))
        self.after(600, self.destroy)


def purge_install(target: Path):
    """在临时目录中运行的清理进程：删除安装目录后再删掉自己。"""
    for _ in range(24):
        try:
            shutil.rmtree(target)
            break
        except FileNotFoundError:
            break
        except Exception:
            time.sleep(0.25)
    me = Path(sys.executable) if getattr(sys, "frozen", False) else Path(__file__).resolve()
    ps = (f"Wait-Process -Id {os.getpid()} -ErrorAction SilentlyContinue;"
          f"Start-Sleep -Milliseconds 300;"
          f"Remove-Item -LiteralPath '{me}' -Force -ErrorAction SilentlyContinue")
    subprocess.Popen([POWERSHELL, "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden",
                      "-Command", ps], creationflags=0x08000000)


def cleanup_stale_purge() -> None:
    """清理上次卸载遗留的临时副本（正常会在数秒内自删）。"""
    try:
        for f in Path(tempfile.gettempdir()).glob("_l10n_purge_*.exe"):
            if time.time() - f.stat().st_mtime > 600:
                f.unlink(missing_ok=True)
    except Exception:
        pass


LICENSE_EN = """MIT License

Copyright (c) 2026 copilot-desktop-l10n contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

NOTE: This license covers only the patcher tool and the translation bundles
authored in this repository. It does not grant any rights to the third-party
application being patched, whose own license terms remain in force.
"""


LICENSE_TEXT = """MIT 许可证

版权所有 (c) 2026 Copilot 本地化补丁器 贡献者

特此免费授予任何获得本软件及相关文档文件副本的人不受限制地处置本软件的权利，包括但不限于使用、复制、修改、合并、发布、分发、再授权或销售本软件副本的权利，并授予获得本软件的人同样的权利，但须满足以下条件：

上述版权声明与本许可声明应包含在本软件的所有副本或主要部分中。

本软件按「原样」提供，不附带任何明示或默示的担保，包括但不限于对适销性、特定用途适用性和不侵权的担保。在任何情况下，作者或版权持有人均不对因本软件或本软件的使用及其他处置而产生的任何索赔、损害或其他责任负责，无论是在合同诉讼、侵权诉讼还是其他诉讼中。

以上为 MIT 许可证的中文参考译文，英文原文见安装包与仓库中的 LICENSE 文件；两者不一致时以英文原文为准。

使用说明

1. 本程序是第三方本地化辅助工具，与 GitHub, Inc. 及 Microsoft Corporation 没有隶属关系，也未获其授权或认可。
2. 本程序不修改 GitHub Copilot 客户端的任何原始文件，只在该程序运行时通过调试端口向其页面注入译文。关闭本程序并重启 GitHub Copilot 即恢复原状。
3. 译文由本项目维护，可能存在不准确之处。界面中的产品名、用户名、本机路径与代码片段保持原文。
4. 使用本程序需要目标程序版本受支持，当前支持 1.7.0。版本不符时补丁器会给出提示而不会强行注入。
5. 安装程序默认安装到 D:\\\\CopilotL10n，可自行更改。卸载会删除安装目录内的程序文件，译文缓存需要另行清理。
"""


def main():
    global DEFAULT_DIR
    silent = "--silent" in sys.argv
    auto = "--auto" in sys.argv
    page = ""
    for arg in sys.argv:
        if arg.startswith("--page="):
            page = arg.split("=", 1)[1]
        elif arg.startswith("--dir="):
            DEFAULT_DIR = arg.split("=", 1)[1]
    if "--purge" in sys.argv:
        purge_install(Path(DEFAULT_DIR))
        return
    cleanup_stale_purge()
    exe_name = Path(sys.executable).name if getattr(sys, "frozen", False) else Path(sys.argv[0]).name
    if "--uninstall" in sys.argv:
        if not _acquire_mutex("CopilotL10n-Uninstall-SingleInstance") \
                or _another_instance_running(exe_name):
            _bring_window_to_front(APP_NAME)
            return
        UninstallApp(silent=silent).mainloop()
        return
    if not _acquire_mutex("CopilotL10n-Setup-SingleInstance") \
            or _another_instance_running(exe_name):
        _bring_window_to_front(APP_NAME)
        return
    app = SetupApp(silent=silent)
    app.auto = auto
    if auto:
        app.run_after.set(False)
        app.after(200, app.start_install)
    elif page in app.PAGES:
        if page == "license":
            app.agree.set(True)
        app.show_page(page)
    app.mainloop()


if __name__ == "__main__":
    main()
