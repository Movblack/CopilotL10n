# -*- coding: utf-8 -*-
"""生成第三批八语增量对照表 work/patch_20261216_c.json。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "patch_20261216_c.json"

ENTRIES: dict[str, dict[str, str]] = {
    "Action completed.": {
        "zh-CN": "操作已完成。", "zh-TW": "操作已完成。", "ja-JP": "操作が完了しました。",
        "ko-KR": "작업 완료됨", "ru-RU": "Операция завершена.",
        "fr-FR": "Action terminée.", "de-DE": "Aktion abgeschlossen.",
        "es-ES": "Acción completada.",
    },
    "Close notification": {
        "zh-CN": "关闭通知", "zh-TW": "關閉通知", "ja-JP": "通知を閉じる",
        "ko-KR": "알림 닫기", "ru-RU": "Скрыть уведомление",
        "fr-FR": "Fermer la notification", "de-DE": "Benachrichtigung schließen",
        "es-ES": "Cerrar notificación",
    },
    "Completion requested": {
        "zh-CN": "已请求完成", "zh-TW": "已請求完成", "ja-JP": "完了が要求されました",
        "ko-KR": "완료 요청됨", "ru-RU": "Завершение запрошено",
        "fr-FR": "Demande d'achèvement", "de-DE": "Abschluss angefordert",
        "es-ES": "Finalización solicitada",
    },
    "Disable auto-merge": {
        "zh-CN": "禁用自动合并", "zh-TW": "停用自動合併", "ja-JP": "自動マージを無効化",
        "ko-KR": "자동 병합 비활성화", "ru-RU": "Отключить авто-слияние",
        "fr-FR": "Désactiver l'auto-fusion", "de-DE": "Automatisches Zusammenführen deaktivieren",
        "es-ES": "Desactivar fusión automática",
    },
    "Don't continue": {
        "zh-CN": "不继续", "zh-TW": "不繼續", "ja-JP": "続行しない",
        "ko-KR": "계속하지 않음", "ru-RU": "Не продолжать",
        "fr-FR": "Ne pas continuer", "de-DE": "Nicht fortfahren",
        "es-ES": "No continuar",
    },
    "Image selected": {
        "zh-CN": "已选择图像", "zh-TW": "已選取影像", "ja-JP": "画像を選択しました",
        "ko-KR": "이미지 선택됨", "ru-RU": "Изображение выбрано",
        "fr-FR": "Image sélectionnée", "de-DE": "Bild ausgewählt",
        "es-ES": "Imagen seleccionada",
    },
    "Invalid list": {
        "zh-CN": "列表无效", "zh-TW": "清單無效", "ja-JP": "リストが無効です",
        "ko-KR": "목록이 잘못되었습니다", "ru-RU": "Недопустимый список",
        "fr-FR": "Liste invalide", "de-DE": "Ungültige Liste",
        "es-ES": "Lista no válida",
    },
    "Loading discussion...": {
        "zh-CN": "正在加载讨论…", "zh-TW": "正在載入討論…", "ja-JP": "議論を読み込み中…",
        "ko-KR": "토론 불러오는 중…", "ru-RU": "Загрузка обсуждения…",
        "fr-FR": "Chargement de la discussion…", "de-DE": "Diskussion wird geladen…",
        "es-ES": "Cargando debate…",
    },
    "Loading overview...": {
        "zh-CN": "正在加载概览…", "zh-TW": "正在載入概覽…", "ja-JP": "概要を読み込み中…",
        "ko-KR": "개요 불러오는 중…", "ru-RU": "Загрузка обзора…",
        "fr-FR": "Chargement de l'aperçu…", "de-DE": "Übersicht wird geladen…",
        "es-ES": "Cargando resumen…",
    },
    "Loading picker...": {
        "zh-CN": "正在加载选择器…", "zh-TW": "正在載入選擇器…", "ja-JP": "セレクタを読み込み中…",
        "ko-KR": "선택기 불러오는 중…", "ru-RU": "Загрузка выбора…",
        "fr-FR": "Chargement du sélecteur…", "de-DE": "Auswahl wird geladen…",
        "es-ES": "Cargando selector…",
    },
    "Markdown formatting": {
        "zh-CN": "Markdown 格式", "zh-TW": "Markdown 格式", "ja-JP": "Markdown の書式",
        "ko-KR": "Markdown 서식", "ru-RU": "Форматирование Markdown",
        "fr-FR": "Formatage Markdown", "de-DE": "Markdown-Formatierung",
        "es-ES": "Formato Markdown",
    },
    "No checks.": {
        "zh-CN": "无检查。", "zh-TW": "無檢查。", "ja-JP": "チェックはありません。",
        "ko-KR": "검사 없음.", "ru-RU": "Проверок нет.",
        "fr-FR": "Aucune vérification.", "de-DE": "Keine Prüfungen.",
        "es-ES": "Sin comprobaciones.",
    },
    "No description.": {
        "zh-CN": "无描述。", "zh-TW": "無描述。", "ja-JP": "説明なし。",
        "ko-KR": "설명 없음.", "ru-RU": "Нет описания.",
        "fr-FR": "Aucune description.", "de-DE": "Keine Beschreibung.",
        "es-ES": "Sin descripción.",
    },
    "Object selected": {
        "zh-CN": "已选择对象", "zh-TW": "已選取物件", "ja-JP": "オブジェクトを選択しました",
        "ko-KR": "객체 선택됨", "ru-RU": "Объект выбран",
        "fr-FR": "Objet sélectionné", "de-DE": "Objekt ausgewählt",
        "es-ES": "Objeto seleccionado",
    },
    "Overview loaded.": {
        "zh-CN": "概览已加载。", "zh-TW": "概覽已載入。", "ja-JP": "概要を読み込みました。",
        "ko-KR": "개요를 불러왔습니다.", "ru-RU": "Обзор загружен.",
        "fr-FR": "Aperçu chargé.", "de-DE": "Übersicht geladen.",
        "es-ES": "Resumen cargado.",
    },
    "Preview CI": {
        "zh-CN": "预览 CI", "zh-TW": "預覽 CI", "ja-JP": "プレビュー CI",
        "ko-KR": "미리보기 CI", "ru-RU": "Превью CI",
        "fr-FR": "Aperçu CI", "de-DE": "CI-Vorschau",
        "es-ES": "Vista previa de CI",
    },
    "Range selected": {
        "zh-CN": "已选择范围", "zh-TW": "已選取範圍", "ja-JP": "範囲を選択しました",
        "ko-KR": "범위 선택됨", "ru-RU": "Диапазон выбран",
        "fr-FR": "Plage sélectionnée", "de-DE": "Bereich ausgewählt",
        "es-ES": "Rango seleccionado",
    },
    "Refresh cancelled.": {
        "zh-CN": "刷新已取消。", "zh-TW": "重新整理已取消。", "ja-JP": "更新がキャンセルされました。",
        "ko-KR": "새로고침이 취소되었습니다.", "ru-RU": "Обновление отменено.",
        "fr-FR": "Actualisation annulée.", "de-DE": "Aktualisierung abgebrochen.",
        "es-ES": "Actualización cancelada.",
    },
    "Reload picker": {
        "zh-CN": "重新加载选择器", "zh-TW": "重新載入選擇器", "ja-JP": "セレクタを再読み込み",
        "ko-KR": "선택기 다시 로드", "ru-RU": "Перезагрузить выбор",
        "fr-FR": "Recharger le sélecteur", "de-DE": "Auswahl neu laden",
        "es-ES": "Recargar selector",
    },
    "Remaining work": {
        "zh-CN": "剩余工作", "zh-TW": "剩餘工作", "ja-JP": "残りの作業",
        "ko-KR": "남은 작업", "ru-RU": "Оставшаяся работа",
        "fr-FR": "Travail restant", "de-DE": "Verbleibende Arbeit",
        "es-ES": "Trabajo restante",
    },
    "Reply posted": {
        "zh-CN": "回复已发布", "zh-TW": "回覆已發布", "ja-JP": "返信を投稿しました",
        "ko-KR": "답변 게시됨", "ru-RU": "Ответ опубликован",
        "fr-FR": "Réponse publiée", "de-DE": "Antwort veröffentlicht",
        "es-ES": "Respuesta publicada",
    },
    "Reset feedback": {
        "zh-CN": "重置反馈", "zh-TW": "重設意見回饋", "ja-JP": "フィードバックをリセット",
        "ko-KR": "피드백 재설정", "ru-RU": "Сбросить отзыв",
        "fr-FR": "Réinitialiser le retour", "de-DE": "Feedback zurücksetzen",
        "es-ES": "Restablecer comentarios",
    },
    "Retry repositories": {
        "zh-CN": "重试仓库", "zh-TW": "重試存放庫", "ja-JP": "リポジトリを再試行",
        "ko-KR": "리포지토리 재시도", "ru-RU": "Повторить репозитории",
        "fr-FR": "Réessayer les dépôts", "de-DE": "Repositories erneut versuchen",
        "es-ES": "Reintentar repositorios",
    },
    "Search participants": {
        "zh-CN": "搜索参与者", "zh-TW": "搜尋參與者", "ja-JP": "参加者を検索",
        "ko-KR": "참여자 검색", "ru-RU": "Поиск участников",
        "fr-FR": "Rechercher les participants", "de-DE": "Teilnehmer suchen",
        "es-ES": "Buscar participantes",
    },
    "Searching repositories...": {
        "zh-CN": "正在搜索仓库…", "zh-TW": "正在搜尋存放庫…", "ja-JP": "リポジトリを検索中…",
        "ko-KR": "리포지토리 검색 중…", "ru-RU": "Поиск репозиториев…",
        "fr-FR": "Recherche des dépôts…", "de-DE": "Repositories werden durchsucht…",
        "es-ES": "Buscando repositorios…",
    },
    "Show everything": {
        "zh-CN": "显示全部", "zh-TW": "顯示全部", "ja-JP": "すべてを表示",
        "ko-KR": "모두 표시", "ru-RU": "Показать всё",
        "fr-FR": "Tout afficher", "de-DE": "Alles anzeigen",
        "es-ES": "Mostrar todo",
    },
    "Slide selected": {
        "zh-CN": "已选择幻灯片", "zh-TW": "已選取投影片", "ja-JP": "スライドを選択しました",
        "ko-KR": "슬라이드 선택됨", "ru-RU": "Слайд выбран",
        "fr-FR": "Diapositive sélectionnée", "de-DE": "Folie ausgewählt",
        "es-ES": "Diapositiva seleccionada",
    },
    "Sort discussion": {
        "zh-CN": "排序讨论", "zh-TW": "排序討論", "ja-JP": "議論を並び替え",
        "ko-KR": "토론 정렬", "ru-RU": "Сортировка обсуждения",
        "fr-FR": "Trier la discussion", "de-DE": "Diskussion sortieren",
        "es-ES": "Ordenar debate",
    },
    "Squash commit": {
        "zh-CN": "压缩提交", "zh-TW": "壓縮提交", "ja-JP": "スカッシュコミット",
        "ko-KR": "스쿼시 커밋", "ru-RU": "Сквош-коммит",
        "fr-FR": "Commit écrasé", "de-DE": "Squash-Commit",
        "es-ES": "Commit combinado",
    },
    "Table selected": {
        "zh-CN": "已选择表格", "zh-TW": "已選取表格", "ja-JP": "表を選択しました",
        "ko-KR": "표 선택됨", "ru-RU": "Таблица выбрана",
        "fr-FR": "Tableau sélectionné", "de-DE": "Tabelle ausgewählt",
        "es-ES": "Tabla seleccionada",
    },
    "Text selected": {
        "zh-CN": "已选择文本", "zh-TW": "已選取文字", "ja-JP": "テキストを選択しました",
        "ko-KR": "텍스트 선택됨", "ru-RU": "Текст выбран",
        "fr-FR": "Texte sélectionné", "de-DE": "Text ausgewählt",
        "es-ES": "Texto seleccionado",
    },
    "Title saved.": {
        "zh-CN": "标题已保存。", "zh-TW": "標題已儲存。", "ja-JP": "タイトルを保存しました。",
        "ko-KR": "제목이 저장되었습니다.", "ru-RU": "Заголовок сохранён.",
        "fr-FR": "Titre enregistré.", "de-DE": "Titel gespeichert.",
        "es-ES": "Título guardado.",
    },
    "Truncated header": {
        "zh-CN": "标题被截断", "zh-TW": "標題被截斷", "ja-JP": "ヘッダーが切り詰められました",
        "ko-KR": "제목이 잘렸습니다", "ru-RU": "Заголовок усечён",
        "fr-FR": "En-tête tronqué", "de-DE": "Überschrift abgeschnitten",
        "es-ES": "Encabezado truncado",
    },
    "Unit tests": {
        "zh-CN": "单元测试", "zh-TW": "單元測試", "ja-JP": "単体テスト",
        "ko-KR": "단위 테스트", "ru-RU": "Модульные тесты",
        "fr-FR": "Tests unitaires", "de-DE": "Komponententests",
        "es-ES": "Pruebas unitarias",
    },
    "Updated by": {
        "zh-CN": "更新者", "zh-TW": "更新者", "ja-JP": "更新者",
        "ko-KR": "수정자", "ru-RU": "Обновлено",
        "fr-FR": "Mis à jour par", "de-DE": "Aktualisiert von",
        "es-ES": "Actualizado por",
    },
    "Use none": {
        "zh-CN": "无", "zh-TW": "無", "ja-JP": "なし",
        "ko-KR": "없음", "ru-RU": "Нет",
        "fr-FR": "Aucun", "de-DE": "Keine",
        "es-ES": "Ninguno",
    },
    "View checks": {
        "zh-CN": "查看检查", "zh-TW": "查看檢查", "ja-JP": "チェックを表示",
        "ko-KR": "검사 보기", "ru-RU": "Просмотреть проверки",
        "fr-FR": "Voir les vérifications", "de-DE": "Prüfungen anzeigen",
        "es-ES": "Ver comprobaciones",
    },
    "WebSocket error": {
        "zh-CN": "WebSocket 错误", "zh-TW": "WebSocket 錯誤", "ja-JP": "WebSocket エラー",
        "ko-KR": "WebSocket 오류", "ru-RU": "Ошибка WebSocket",
        "fr-FR": "Erreur WebSocket", "de-DE": "WebSocket-Fehler",
        "es-ES": "Error de WebSocket",
    },
    "check again": {
        "zh-CN": "重新检查", "zh-TW": "重新檢查", "ja-JP": "再度確認",
        "ko-KR": "다시 확인", "ru-RU": "Проверить ещё раз",
        "fr-FR": "Vérifier à nouveau", "de-DE": "Erneut prüfen",
        "es-ES": "Comprobar de nuevo",
    },
    "just now": {
        "zh-CN": "刚刚", "zh-TW": "剛剛", "ja-JP": "たった今",
        "ko-KR": "방금", "ru-RU": "Только что",
        "fr-FR": "À l'instant", "de-DE": "Gerade eben",
        "es-ES": "Ahora mismo",
    },
    "too large": {
        "zh-CN": "过大", "zh-TW": "過大", "ja-JP": "大きすぎます",
        "ko-KR": "너무 큼", "ru-RU": "Слишком велико",
        "fr-FR": "Trop grand", "de-DE": "Zu groß",
        "es-ES": "Demasiado grande",
    },
    "validation failed": {
        "zh-CN": "验证失败", "zh-TW": "驗證失敗", "ja-JP": "検証に失敗しました",
        "ko-KR": "유효성 검사 실패", "ru-RU": "Проверка не пройдена",
        "fr-FR": "Validation échouée", "de-DE": "Validierung fehlgeschlagen",
        "es-ES": "Validación fallida",
    },
    "Integration validation": {
        "zh-CN": "集成验证", "zh-TW": "整合驗證", "ja-JP": "統合検証",
        "ko-KR": "통합 검증", "ru-RU": "Интеграционная проверка",
        "fr-FR": "Validation d'intégration", "de-DE": "Integrationsvalidierung",
        "es-ES": "Validación de integración",
    },
    "Lint validation": {
        "zh-CN": "代码检查", "zh-TW": "程式碼檢查", "ja-JP": "リント検証",
        "ko-KR": "린트 검사", "ru-RU": "Проверка линтером",
        "fr-FR": "Validation lint", "de-DE": "Lint-Prüfung",
        "es-ES": "Comprobación de lint",
    },
    "Build validation": {
        "zh-CN": "生成验证", "zh-TW": "建置驗證", "ja-JP": "ビルド検証",
        "ko-KR": "빌드 검증", "ru-RU": "Проверка сборки",
        "fr-FR": "Validation du build", "de-DE": "Build-Prüfung",
        "es-ES": "Validación de compilación",
    },
    "Binding changed": {
        "zh-CN": "绑定已更改", "zh-TW": "繫結已變更", "ja-JP": "バインドが変更されました",
        "ko-KR": "바인딩 변경됨", "ru-RU": "Привязка изменена",
        "fr-FR": "Liaison modifiée", "de-DE": "Bindung geändert",
        "es-ES": "Vinculación cambiada",
    },
    "By design": {
        "zh-CN": "按设计", "zh-TW": "依設計", "ja-JP": "仕様どおり",
        "ko-KR": "설계상", "ru-RU": "По замыслу",
        "fr-FR": "Par conception", "de-DE": "Entwurfsbedingt",
        "es-ES": "Por diseño",
    },
    "By user": {
        "zh-CN": "由用户", "zh-TW": "由使用者", "ja-JP": "ユーザーによる",
        "ko-KR": "사용자에 의해", "ru-RU": "Пользователем",
        "fr-FR": "Par l'utilisateur", "de-DE": "Durch Benutzer",
        "es-ES": "Por usuario",
    },
    "Semi-linear merge": {
        "zh-CN": "半线性合并", "zh-TW": "半線性合併", "ja-JP": "セミリニアマージ",
        "ko-KR": "세미 리니어 병합", "ru-RU": "Полулинейное слияние",
        "fr-FR": "Fusion semi-linéaire", "de-DE": "Semi-lineares Zusammenführen",
        "es-ES": "Fusión semilineal",
    },
    "GitHub app": {
        "zh-CN": "GitHub 应用", "zh-TW": "GitHub 應用程式", "ja-JP": "GitHub アプリ",
        "ko-KR": "GitHub 앱", "ru-RU": "Приложение GitHub",
        "fr-FR": "Application GitHub", "de-DE": "GitHub-App",
        "es-ES": "Aplicación GitHub",
    },
}


def main() -> None:
    patch: dict[str, dict[str, str]] = {}
    for en, by_lang in ENTRIES.items():
        for lang, val in by_lang.items():
            patch.setdefault(lang, {})[en] = val
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(patch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"生成 {OUT}，共 {len(ENTRIES)} 条")


if __name__ == "__main__":
    main()
