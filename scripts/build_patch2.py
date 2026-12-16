# -*- coding: utf-8 -*-
"""生成第二批八语增量对照表 work/patch_20261216_b.json。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "patch_20261216_b.json"

# 每条：英文原文 -> {lang: 译文}
ENTRIES: dict[str, dict[str, str]] = {
    "Basic authentication": {
        "zh-CN": "基本身份验证", "zh-TW": "基本驗證", "ja-JP": "基本認証",
        "ko-KR": "기본 인증", "ru-RU": "Базовая аутентификация",
        "fr-FR": "Authentification de base", "de-DE": "Basisauthentifizierung",
        "es-ES": "Autenticación básica",
    },
    "Negotiate authentication": {
        "zh-CN": "协商身份验证", "zh-TW": "交涉驗證", "ja-JP": "ネゴシエート認証",
        "ko-KR": "Negotiate 인증", "ru-RU": "Аутентификация Negotiate",
        "fr-FR": "Authentification Negotiate", "de-DE": "Negotiate-Authentifizierung",
        "es-ES": "Autenticación Negotiate",
    },
    "Dynamic context board": {
        "zh-CN": "动态上下文面板", "zh-TW": "動態內容面板", "ja-JP": "動的コンテキストボード",
        "ko-KR": "동적 컨텍스트 보드", "ru-RU": "Панель динамического контекста",
        "fr-FR": "Panneau de contexte dynamique", "de-DE": "Dynamisches Kontextboard",
        "es-ES": "Panel de contexto dinámico",
    },
    "Disk usage high": {
        "zh-CN": "磁盘空间不足", "zh-TW": "磁碟空間不足", "ja-JP": "ディスク容量不足",
        "ko-KR": "디스크 사용량 높음", "ru-RU": "Диск переполнен",
        "fr-FR": "Espace disque faible", "de-DE": "Festplattenbelegung hoch",
        "es-ES": "Uso de disco alto",
    },
    "Processing started": {
        "zh-CN": "处理已开始", "zh-TW": "處理已開始", "ja-JP": "処理を開始しました",
        "ko-KR": "처리 시작됨", "ru-RU": "Обработка начата",
        "fr-FR": "Traitement démarré", "de-DE": "Verarbeitung gestartet",
        "es-ES": "Procesamiento iniciado",
    },
    "Proxy resolution": {
        "zh-CN": "代理解析", "zh-TW": "代理解析", "ja-JP": "プロキシ解決",
        "ko-KR": "프록시 해석", "ru-RU": "Разрешение прокси",
        "fr-FR": "Résolution du proxy", "de-DE": "Proxyauflösung",
        "es-ES": "Resolución de proxy",
    },
    "health check": {
        "zh-CN": "健康检查", "zh-TW": "健康檢查", "ja-JP": "ヘルスチェック",
        "ko-KR": "헬스 체크", "ru-RU": "Проверка работоспособности",
        "fr-FR": "Vérification de santé", "de-DE": "Gesundheitsprüfung",
        "es-ES": "Comprobación de estado",
    },
    "not authenticated": {
        "zh-CN": "未认证", "zh-TW": "未驗證", "ja-JP": "認証されていません",
        "ko-KR": "인증되지 않음", "ru-RU": "Не аутентифицировано",
        "fr-FR": "Non authentifié", "de-DE": "Nicht authentifiziert",
        "es-ES": "No autenticado",
    },
    "not yet": {
        "zh-CN": "尚未", "zh-TW": "尚未", "ja-JP": "まだ",
        "ko-KR": "아직", "ru-RU": "Пока нет",
        "fr-FR": "Pas encore", "de-DE": "Noch nicht",
        "es-ES": "Todavía no",
    },
    "no policy": {
        "zh-CN": "无策略", "zh-TW": "無原則", "ja-JP": "ポリシーなし",
        "ko-KR": "정책 없음", "ru-RU": "Политика отсутствует",
        "fr-FR": "Aucune politique", "de-DE": "Keine Richtlinie",
        "es-ES": "Sin política",
    },
    "no pull request": {
        "zh-CN": "无拉取请求", "zh-TW": "無拉取請求", "ja-JP": "プルリクエストなし",
        "ko-KR": "풀 리퀘스트 없음", "ru-RU": "Запрос на слияние отсутствует",
        "fr-FR": "Aucune demande de tirage", "de-DE": "Kein Pull-Request",
        "es-ES": "Sin solicitud de pull",
    },
    "no such task": {
        "zh-CN": "无此任务", "zh-TW": "無此工作", "ja-JP": "そのようなタスクはありません",
        "ko-KR": "해당 작업 없음", "ru-RU": "Задача не найдена",
        "fr-FR": "Aucune tâche correspondante", "de-DE": "Keine solche Aufgabe",
        "es-ES": "No existe tal tarea",
    },
    "not a repository": {
        "zh-CN": "不是仓库", "zh-TW": "非存放庫", "ja-JP": "リポジトリではありません",
        "ko-KR": "리포지토리가 아님", "ru-RU": "Не является репозиторием",
        "fr-FR": "Pas un dépôt", "de-DE": "Kein Repository",
        "es-ES": "No es un repositorio",
    },
    "Unknown reason": {
        "zh-CN": "未知原因", "zh-TW": "未知原因", "ja-JP": "不明な理由",
        "ko-KR": "알 수 없는 이유", "ru-RU": "Неизвестная причина",
        "fr-FR": "Raison inconnue", "de-DE": "Unbekannter Grund",
        "es-ES": "Razón desconocida",
    },
    "share this run": {
        "zh-CN": "分享本次运行", "zh-TW": "分享本次執行", "ja-JP": "この実行を共有",
        "ko-KR": "이 실행 공유", "ru-RU": "Поделиться этим запуском",
        "fr-FR": "Partager cette exécution", "de-DE": "Diesen Lauf teilen",
        "es-ES": "Compartir esta ejecución",
    },
    "Workflow result": {
        "zh-CN": "工作流结果", "zh-TW": "工作流程結果", "ja-JP": "ワークフロー結果",
        "ko-KR": "워크플로 결과", "ru-RU": "Результат рабочего процесса",
        "fr-FR": "Résultat du workflow", "de-DE": "Workflow-Ergebnis",
        "es-ES": "Resultado del flujo de trabajo",
    },
    "System info": {
        "zh-CN": "系统信息", "zh-TW": "系統資訊", "ja-JP": "システム情報",
        "ko-KR": "시스템 정보", "ru-RU": "Системная информация",
        "fr-FR": "Informations système", "de-DE": "Systeminfo",
        "es-ES": "Información del sistema",
    },
    "profile photo": {
        "zh-CN": "头像", "zh-TW": "大頭照", "ja-JP": "プロフィール画像",
        "ko-KR": "프로필 사진", "ru-RU": "Фото профиля",
        "fr-FR": "Photo de profil", "de-DE": "Profilfoto",
        "es-ES": "Foto de perfil",
    },
    "project name": {
        "zh-CN": "项目名称", "zh-TW": "專案名稱", "ja-JP": "プロジェクト名",
        "ko-KR": "프로젝트 이름", "ru-RU": "Название проекта",
        "fr-FR": "Nom du projet", "de-DE": "Projektname",
        "es-ES": "Nombre del proyecto",
    },
    "pull requests": {
        "zh-CN": "拉取请求", "zh-TW": "拉取請求", "ja-JP": "プルリクエスト",
        "ko-KR": "풀 리퀘스트", "ru-RU": "Запросы на слияние",
        "fr-FR": "Demandes de tirage", "de-DE": "Pull-Requests",
        "es-ES": "Solicitudes de pull",
    },
    "repository ID": {
        "zh-CN": "仓库 ID", "zh-TW": "存放庫 ID", "ja-JP": "リポジトリ ID",
        "ko-KR": "리포지토리 ID", "ru-RU": "ID репозитория",
        "fr-FR": "ID du dépôt", "de-DE": "Repository-ID",
        "es-ES": "ID del repositorio",
    },
    "session status": {
        "zh-CN": "会话状态", "zh-TW": "工作階段狀態", "ja-JP": "セッション状態",
        "ko-KR": "세션 상태", "ru-RU": "Состояние сессии",
        "fr-FR": "État de la session", "de-DE": "Sitzungsstatus",
        "es-ES": "Estado de la sesión",
    },
    "account ID": {
        "zh-CN": "账户 ID", "zh-TW": "帳戶 ID", "ja-JP": "アカウント ID",
        "ko-KR": "계정 ID", "ru-RU": "ID учётной записи",
        "fr-FR": "ID du compte", "de-DE": "Konto-ID",
        "es-ES": "ID de cuenta",
    },
    "branch ref": {
        "zh-CN": "分支引用", "zh-TW": "分支參考", "ja-JP": "ブランチ参照",
        "ko-KR": "분기 참조", "ru-RU": "Ссылка на ветку",
        "fr-FR": "Référence de branche", "de-DE": "Branch-Referenz",
        "es-ES": "Referencia de rama",
    },
    "merge conflict": {
        "zh-CN": "合并冲突", "zh-TW": "合併衝突", "ja-JP": "マージ競合",
        "ko-KR": "병합 충돌", "ru-RU": "Конфликт слияния",
        "fr-FR": "Conflit de fusion", "de-DE": "Merge-Konflikt",
        "es-ES": "Conflicto de fusión",
    },
    "Review options": {
        "zh-CN": "评审选项", "zh-TW": "評審選項", "ja-JP": "レビューオプション",
        "ko-KR": "리뷰 옵션", "ru-RU": "Параметры обзора",
        "fr-FR": "Options de revue", "de-DE": "Rezensionsoptionen",
        "es-ES": "Opciones de revisión",
    },
    "Resolved comments": {
        "zh-CN": "已解决评论", "zh-TW": "已解決評論", "ja-JP": "解決済みコメント",
        "ko-KR": "해결된 댓글", "ru-RU": "Разрешённые комментарии",
        "fr-FR": "Commentaires résolus", "de-DE": "Gelöste Kommentare",
        "es-ES": "Comentarios resueltos",
    },
    "Response limit": {
        "zh-CN": "响应上限", "zh-TW": "回應上限", "ja-JP": "応答上限",
        "ko-KR": "응답 한도", "ru-RU": "Лимит ответа",
        "fr-FR": "Limite de réponse", "de-DE": "Antwortlimit",
        "es-ES": "Límite de respuesta",
    },
    "Save draft": {
        "zh-CN": "保存草稿", "zh-TW": "儲存草稿", "ja-JP": "下書きを保存",
        "ko-KR": "초안 저장", "ru-RU": "Сохранить черновик",
        "fr-FR": "Enregistrer le brouillon", "de-DE": "Entwurf speichern",
        "es-ES": "Guardar borrador",
    },
    "Save comment": {
        "zh-CN": "保存评论", "zh-TW": "儲存評論", "ja-JP": "コメントを保存",
        "ko-KR": "댓글 저장", "ru-RU": "Сохранить комментарий",
        "fr-FR": "Enregistrer le commentaire", "de-DE": "Kommentar speichern",
        "es-ES": "Guardar comentario",
    },
    "Save description": {
        "zh-CN": "保存描述", "zh-TW": "儲存描述", "ja-JP": "説明を保存",
        "ko-KR": "설명 저장", "ru-RU": "Сохранить описание",
        "fr-FR": "Enregistrer la description", "de-DE": "Beschreibung speichern",
        "es-ES": "Guardar descripción",
    },
    "All comments": {
        "zh-CN": "全部评论", "zh-TW": "所有評論", "ja-JP": "すべてのコメント",
        "ko-KR": "모든 댓글", "ru-RU": "Все комментарии",
        "fr-FR": "Tous les commentaires", "de-DE": "Alle Kommentare",
        "es-ES": "Todos los comentarios",
    },
    "Active comments": {
        "zh-CN": "有效评论", "zh-TW": "有效評論", "ja-JP": "アクティブなコメント",
        "ko-KR": "활성 댓글", "ru-RU": "Активные комментарии",
        "fr-FR": "Commentaires actifs", "de-DE": "Aktive Kommentare",
        "es-ES": "Comentarios activos",
    },
    "Assigned to": {
        "zh-CN": "指派给", "zh-TW": "指派給", "ja-JP": "割り当て先",
        "ko-KR": "담당자", "ru-RU": "Назначено",
        "fr-FR": "Affecté à", "de-DE": "Zugewiesen an",
        "es-ES": "Asignado a",
    },
    "Comment editor": {
        "zh-CN": "评论编辑器", "zh-TW": "評論編輯器", "ja-JP": "コメントエディタ",
        "ko-KR": "댓글 편집기", "ru-RU": "Редактор комментариев",
        "fr-FR": "Éditeur de commentaires", "de-DE": "Kommentareditor",
        "es-ES": "Editor de comentarios",
    },
    "Comment thread": {
        "zh-CN": "评论线程", "zh-TW": "評論執行緒", "ja-JP": "コメントスレッド",
        "ko-KR": "댓글 스레드", "ru-RU": "Цепочка комментариев",
        "fr-FR": "Fil de commentaires", "de-DE": "Kommentarthread",
        "es-ES": "Hilo de comentarios",
    },
    "Description editor": {
        "zh-CN": "描述编辑器", "zh-TW": "描述編輯器", "ja-JP": "説明エディタ",
        "ko-KR": "설명 편집기", "ru-RU": "Редактор описания",
        "fr-FR": "Éditeur de description", "de-DE": "Beschreibungseditor",
        "es-ES": "Editor de descripción",
    },
    "Edit Markdown": {
        "zh-CN": "编辑 Markdown", "zh-TW": "編輯 Markdown", "ja-JP": "Markdown を編集",
        "ko-KR": "Markdown 편집", "ru-RU": "Редактировать Markdown",
        "fr-FR": "Modifier Markdown", "de-DE": "Markdown bearbeiten",
        "es-ES": "Editar Markdown",
    },
    "Edit title": {
        "zh-CN": "编辑标题", "zh-TW": "編輯標題", "ja-JP": "タイトルを編集",
        "ko-KR": "제목 수정", "ru-RU": "Редактировать заголовок",
        "fr-FR": "Modifier le titre", "de-DE": "Titel bearbeiten",
        "es-ES": "Editar título",
    },
    "General comment": {
        "zh-CN": "普通评论", "zh-TW": "一般評論", "ja-JP": "一般コメント",
        "ko-KR": "일반 댓글", "ru-RU": "Общий комментарий",
        "fr-FR": "Commentaire général", "de-DE": "Allgemeiner Kommentar",
        "es-ES": "Comentario general",
    },
    "Integration tests": {
        "zh-CN": "集成测试", "zh-TW": "整合測試", "ja-JP": "統合テスト",
        "ko-KR": "통합 테스트", "ru-RU": "Интеграционные тесты",
        "fr-FR": "Tests d'intégration", "de-DE": "Integrationstests",
        "es-ES": "Pruebas de integración",
    },
    "No comments.": {
        "zh-CN": "无评论", "zh-TW": "無評論", "ja-JP": "コメントはありません",
        "ko-KR": "댓글이 없습니다.", "ru-RU": "Комментарии отсутствуют.",
        "fr-FR": "Aucun commentaire.", "de-DE": "Keine Kommentare.",
        "es-ES": "Sin comentarios.",
    },
    "No description": {
        "zh-CN": "无描述", "zh-TW": "無描述", "ja-JP": "説明なし",
        "ko-KR": "설명 없음", "ru-RU": "Нет описания",
        "fr-FR": "Aucune description", "de-DE": "Keine Beschreibung",
        "es-ES": "Sin descripción",
    },
    "No errors": {
        "zh-CN": "无错误", "zh-TW": "無錯誤", "ja-JP": "エラーなし",
        "ko-KR": "오류 없음", "ru-RU": "Ошибок нет",
        "fr-FR": "Aucune erreur", "de-DE": "Keine Fehler",
        "es-ES": "Sin errores",
    },
    "No vote": {
        "zh-CN": "未投票", "zh-TW": "未投票", "ja-JP": "投票なし",
        "ko-KR": "투표 안 함", "ru-RU": "Голоса нет",
        "fr-FR": "Aucun vote", "de-DE": "Keine Stimme",
        "es-ES": "Sin voto",
    },
    "Not reported": {
        "zh-CN": "未报告", "zh-TW": "未回報", "ja-JP": "報告されていません",
        "ko-KR": "신고되지 않음", "ru-RU": "Не сообщается",
        "fr-FR": "Non signalé", "de-DE": "Nicht gemeldet",
        "es-ES": "No reportado",
    },
    "Original estimate": {
        "zh-CN": "原始估算", "zh-TW": "原始估算", "ja-JP": "当初見積もり",
        "ko-KR": "원래 추정", "ru-RU": "Исходная оценка",
        "fr-FR": "Estimation d'origine", "de-DE": "Ursprünglicher Aufwand",
        "es-ES": "Estimación original",
    },
    "Policy details": {
        "zh-CN": "策略详情", "zh-TW": "策略詳情", "ja-JP": "ポリシー詳細",
        "ko-KR": "정책 세부 정보", "ru-RU": "Подробности политики",
        "fr-FR": "Détails de la politique", "de-DE": "Richtliniendetails",
        "es-ES": "Detalles de política",
    },
    "Preview Markdown": {
        "zh-CN": "预览 Markdown", "zh-TW": "預覽 Markdown", "ja-JP": "Markdown をプレビュー",
        "ko-KR": "Markdown 미리보기", "ru-RU": "Предпросмотр Markdown",
        "fr-FR": "Aperçu Markdown", "de-DE": "Markdown-Vorschau",
        "es-ES": "Vista previa de Markdown",
    },
    "PR title": {
        "zh-CN": "PR 标题", "zh-TW": "PR 標題", "ja-JP": "PR タイトル",
        "ko-KR": "PR 제목", "ru-RU": "Заголовок PR",
        "fr-FR": "Titre de la PR", "de-DE": "PR-Titel",
        "es-ES": "Título del PR",
    },
    "Repro steps": {
        "zh-CN": "复现步骤", "zh-TW": "重現步驟", "ja-JP": "再現手順",
        "ko-KR": "재현 단계", "ru-RU": "Шаги воспроизведения",
        "fr-FR": "Étapes de reproduction", "de-DE": "Reproduktionsschritte",
        "es-ES": "Pasos para reproducir",
    },
    "Requested reviewer": {
        "zh-CN": "请求的评审人", "zh-TW": "已請求的評審人", "ja-JP": "リクエスト済みレビュアー",
        "ko-KR": "요청된 검토자", "ru-RU": "Запрошенный рецензент",
        "fr-FR": "Relecteur demandé", "de-DE": "Angeforderter Reviewer",
        "es-ES": "Revisor solicitado",
    },
    "Story points": {
        "zh-CN": "故事点", "zh-TW": "故事點", "ja-JP": "ストーリーポイント",
        "ko-KR": "스토리 포인트", "ru-RU": "Оценка по сюжету",
        "fr-FR": "Points d'histoire", "de-DE": "Story-Punkte",
        "es-ES": "Puntos de historia",
    },
    "Work item": {
        "zh-CN": "工作项", "zh-TW": "工作項目", "ja-JP": "作業項目",
        "ko-KR": "작업 항목", "ru-RU": "Рабочий элемент",
        "fr-FR": "Élément de travail", "de-DE": "Arbeitselement",
        "es-ES": "Elemento de trabajo",
    },
    "Work items": {
        "zh-CN": "工作项", "zh-TW": "工作項目", "ja-JP": "作業項目",
        "ko-KR": "작업 항목", "ru-RU": "Рабочие элементы",
        "fr-FR": "Éléments de travail", "de-DE": "Arbeitselemente",
        "es-ES": "Elementos de trabajo",
    },
    "Acceptance criteria": {
        "zh-CN": "验收标准", "zh-TW": "驗收標準", "ja-JP": "受入基準",
        "ko-KR": "인수 기준", "ru-RU": "Критерии приёмки",
        "fr-FR": "Critères d'acceptation", "de-DE": "Abnahmekriterien",
        "es-ES": "Criterios de aceptación",
    },
    "Code coverage": {
        "zh-CN": "代码覆盖率", "zh-TW": "程式碼覆蓋率", "ja-JP": "コードカバレッジ",
        "ko-KR": "코드 커버리지", "ru-RU": "Покрытие кода",
        "fr-FR": "Couverture du code", "de-DE": "Codeabdeckung",
        "es-ES": "Cobertura de código",
    },
    "Build task": {
        "zh-CN": "生成任务", "zh-TW": "建置工作", "ja-JP": "ビルドタスク",
        "ko-KR": "빌드 작업", "ru-RU": "Задача сборки",
        "fr-FR": "Tâche de build", "de-DE": "Build-Aufgabe",
        "es-ES": "Tarea de compilación",
    },
    "Completed work": {
        "zh-CN": "已完成工作", "zh-TW": "已完成工作", "ja-JP": "完了した作業",
        "ko-KR": "완료된 작업", "ru-RU": "Завершённая работа",
        "fr-FR": "Travail terminé", "de-DE": "Abgeschlossene Arbeit",
        "es-ES": "Trabajo completado",
    },
    "Reviewer search": {
        "zh-CN": "评审人搜索", "zh-TW": "評審人搜尋", "ja-JP": "レビュアー検索",
        "ko-KR": "검토자 검색", "ru-RU": "Поиск рецензента",
        "fr-FR": "Recherche de relecteur", "de-DE": "Reviewer-Suche",
        "es-ES": "Búsqueda de revisores",
    },
    "Add a comment...": {
        "zh-CN": "添加评论…", "zh-TW": "新增評論…", "ja-JP": "コメントを追加…",
        "ko-KR": "댓글 추가…", "ru-RU": "Добавить комментарий…",
        "fr-FR": "Ajouter un commentaire…", "de-DE": "Kommentar hinzufügen…",
        "es-ES": "Añadir un comentario…",
    },
    "Cancel build": {
        "zh-CN": "取消生成", "zh-TW": "取消建置", "ja-JP": "ビルドをキャンセル",
        "ko-KR": "빌드 취소", "ru-RU": "Отменить сборку",
        "fr-FR": "Annuler le build", "de-DE": "Build abbrechen",
        "es-ES": "Cancelar compilación",
    },
    "Change comment status": {
        "zh-CN": "更改评论状态", "zh-TW": "變更評論狀態", "ja-JP": "コメントの状態を変更",
        "ko-KR": "댓글 상태 변경", "ru-RU": "Изменить состояние комментария",
        "fr-FR": "Changer le statut du commentaire", "de-DE": "Kommentarstatus ändern",
        "es-ES": "Cambiar estado del comentario",
    },
    "Close details": {
        "zh-CN": "关闭详情", "zh-TW": "關閉詳情", "ja-JP": "詳細を閉じる",
        "ko-KR": "세부 정보 닫기", "ru-RU": "Скрыть подробности",
        "fr-FR": "Fermer les détails", "de-DE": "Details schließen",
        "es-ES": "Cerrar detalles",
    },
    "Copy comment thread link": {
        "zh-CN": "复制评论线程链接", "zh-TW": "複製評論執行緒連結", "ja-JP": "コメントスレッドのリンクをコピー",
        "ko-KR": "댓글 스레드 링크 복사", "ru-RU": "Скопировать ссылку на цепочку",
        "fr-FR": "Copier le lien du fil", "de-DE": "Kommentarthread-Link kopieren",
        "es-ES": "Copiar enlace del hilo",
    },
    "Edit pull request description": {
        "zh-CN": "编辑拉取请求描述", "zh-TW": "編輯拉取請求描述", "ja-JP": "プルリクエストの説明を編集",
        "ko-KR": "풀 리퀘스트 설명 수정", "ru-RU": "Редактировать описание запроса",
        "fr-FR": "Modifier la description de la demande", "de-DE": "Beschreibung des Pull-Requests bearbeiten",
        "es-ES": "Editar descripción de la solicitud",
    },
    "Edit pull request title": {
        "zh-CN": "编辑拉取请求标题", "zh-TW": "編輯拉取請求標題", "ja-JP": "プルリクエストのタイトルを編集",
        "ko-KR": "풀 리퀘스트 제목 수정", "ru-RU": "Редактировать заголовок запроса",
        "fr-FR": "Modifier le titre de la demande", "de-DE": "Titel des Pull-Requests bearbeiten",
        "es-ES": "Editar título de la solicitud",
    },
    "Edit staged comment": {
        "zh-CN": "编辑暂存评论", "zh-TW": "編輯暫存評論", "ja-JP": "ステージ済みコメントを編集",
        "ko-KR": "임시 댓글 수정", "ru-RU": "Редактировать сохранённый комментарий",
        "fr-FR": "Modifier le commentaire en brouillon", "de-DE": "Staged-Kommentar bearbeiten",
        "es-ES": "Editar comentario preparado",
    },
    "Fix requested": {
        "zh-CN": "要求修改", "zh-TW": "要求修改", "ja-JP": "修正要求",
        "ko-KR": "수정 요청됨", "ru-RU": "Требуется исправление",
        "fr-FR": "Correction demandée", "de-DE": "Änderung angefordert",
        "es-ES": "Se solicita corrección",
    },
    "Make required": {
        "zh-CN": "设为必需", "zh-TW": "設為必要", "ja-JP": "必須に設定",
        "ko-KR": "필수로 설정", "ru-RU": "Сделать обязательным",
        "fr-FR": "Rendre obligatoire", "de-DE": "Als Pflicht festlegen",
        "es-ES": "Marcar como obligatorio",
    },
    "Pull request actions": {
        "zh-CN": "拉取请求操作", "zh-TW": "拉取請求操作", "ja-JP": "プルリクエスト操作",
        "ko-KR": "풀 리퀘스트 작업", "ru-RU": "Действия с запросом",
        "fr-FR": "Actions de la demande", "de-DE": "Pull-Request-Aktionen",
        "es-ES": "Acciones de la solicitud",
    },
    "Pull request update": {
        "zh-CN": "拉取请求更新", "zh-TW": "拉取請求更新", "ja-JP": "プルリクエスト更新",
        "ko-KR": "풀 리퀘스트 업데이트", "ru-RU": "Обновление запроса",
        "fr-FR": "Mise à jour de la demande", "de-DE": "Pull-Request-Aktualisierung",
        "es-ES": "Actualización de la solicitud",
    },
    "Remove staged comment": {
        "zh-CN": "移除暂存评论", "zh-TW": "移除暫存評論", "ja-JP": "ステージ済みコメントを削除",
        "ko-KR": "임시 댓글 삭제", "ru-RU": "Удалить сохранённый комментарий",
        "fr-FR": "Supprimer le commentaire en brouillon", "de-DE": "Staged-Kommentar entfernen",
        "es-ES": "Eliminar comentario preparado",
    },
    "Reply and resolve": {
        "zh-CN": "回复并解决", "zh-TW": "回覆並解決", "ja-JP": "返信して解決",
        "ko-KR": "답변하고 해결", "ru-RU": "Ответить и разрешить",
        "fr-FR": "Répondre et résoudre", "de-DE": "Antworten und auflösen",
        "es-ES": "Responder y resolver",
    },
    "Rerun build": {
        "zh-CN": "重新运行生成", "zh-TW": "重新執行建置", "ja-JP": "ビルドを再実行",
        "ko-KR": "빌드 다시 실행", "ru-RU": "Повторить сборку",
        "fr-FR": "Relancer le build", "de-DE": "Build erneut ausführen",
        "es-ES": "Volver a compilar",
    },
    "Submit staged comments": {
        "zh-CN": "提交暂存评论", "zh-TW": "提交暫存評論", "ja-JP": "ステージ済みコメントを投稿",
        "ko-KR": "임시 댓글 제출", "ru-RU": "Отправить сохранённые комментарии",
        "fr-FR": "Soumettre les commentaires en brouillon", "de-DE": "Staged-Kommentare einreichen",
        "es-ES": "Enviar comentarios preparados",
    },
    "Submitting action...": {
        "zh-CN": "正在提交操作…", "zh-TW": "正在提交操作…", "ja-JP": "操作を送信中…",
        "ko-KR": "작업 제출 중…", "ru-RU": "Отправка действия…",
        "fr-FR": "Envoi de l'action…", "de-DE": "Aktion wird gesendet…",
        "es-ES": "Enviando acción…",
    },
    "Wait for author": {
        "zh-CN": "等待作者", "zh-TW": "等待作者", "ja-JP": "著者を待機",
        "ko-KR": "작성자 대기", "ru-RU": "Ожидание автора",
        "fr-FR": "En attente de l'auteur", "de-DE": "Auf Autor warten",
        "es-ES": "Esperar al autor",
    },
    "Won't fix": {
        "zh-CN": "不予修复", "zh-TW": "不予修復", "ja-JP": "修正しません",
        "ko-KR": "수정하지 않음", "ru-RU": "Не будет исправлено",
        "fr-FR": "Non corrigé", "de-DE": "Nicht behoben",
        "es-ES": "No se corregirá",
    },
    "comments in thread": {
        "zh-CN": "线程内评论", "zh-TW": "執行緒內評論", "ja-JP": "スレッド内のコメント",
        "ko-KR": "스레드 내 댓글", "ru-RU": "Комментарии в цепочке",
        "fr-FR": "Commentaires du fil", "de-DE": "Kommentare im Thread",
        "es-ES": "Comentarios en el hilo",
    },
    "Could not start the PowerPoint viewer.": {
        "zh-CN": "无法启动 PowerPoint 查看器。", "zh-TW": "無法啟動 PowerPoint 檢視器。",
        "ja-JP": "PowerPoint ビューアを起動できませんでした。", "ko-KR": "PowerPoint 뷰어를 시작할 수 없습니다.",
        "ru-RU": "Не удалось запустить средство просмотра PowerPoint.", "fr-FR": "Impossible de démarrer la visionneuse PowerPoint.",
        "de-DE": "PowerPoint-Viewer konnte nicht gestartet werden.", "es-ES": "No se pudo iniciar el visor de PowerPoint.",
    },
    "Invalid PowerPoint image encoding.": {
        "zh-CN": "无效的 PowerPoint 图片编码。", "zh-TW": "無效的 PowerPoint 圖片編碼。",
        "ja-JP": "PowerPoint の画像エンコードが無効です。", "ko-KR": "PowerPoint 이미지 인코딩이 잘못되었습니다.",
        "ru-RU": "Недопустимое кодирование изображения PowerPoint.", "fr-FR": "Encodage d'image PowerPoint invalide.",
        "de-DE": "Ungültige PowerPoint-Bildkodierung.", "es-ES": "Codificación de imagen de PowerPoint no válida.",
    },
    "Invalid PowerPoint table range.": {
        "zh-CN": "无效的 PowerPoint 表格范围。", "zh-TW": "無效的 PowerPoint 表格範圍。",
        "ja-JP": "PowerPoint の表範囲が無効です。", "ko-KR": "PowerPoint 표 범위가 잘못되었습니다.",
        "ru-RU": "Недопустимый диапазон таблицы PowerPoint.", "fr-FR": "Plage de tableau PowerPoint invalide.",
        "de-DE": "Ungültiger PowerPoint-Tabellenbereich.", "es-ES": "Rango de tabla de PowerPoint no válido.",
    },
    "Invalid PowerPoint text selection.": {
        "zh-CN": "无效的 PowerPoint 文本选择。", "zh-TW": "無效的 PowerPoint 文字選取。",
        "ja-JP": "PowerPoint のテキスト選択が無効です。", "ko-KR": "PowerPoint 텍스트 선택이 잘못되었습니다.",
        "ru-RU": "Недопустимый выделенный текст PowerPoint.", "fr-FR": "Sélection de texte PowerPoint invalide.",
        "de-DE": "Ungültige PowerPoint-Textauswahl.", "es-ES": "Selección de texto de PowerPoint no válida.",
    },
    "PowerPoint selection is too complex.": {
        "zh-CN": "PowerPoint 选择内容过于复杂。", "zh-TW": "PowerPoint 選取內容過於複雜。",
        "ja-JP": "PowerPoint の選択範囲が複雑すぎます。", "ko-KR": "PowerPoint 선택 내용이 너무 복잡합니다.",
        "ru-RU": "Выделение в PowerPoint слишком сложное.", "fr-FR": "La sélection PowerPoint est trop complexe.",
        "de-DE": "PowerPoint-Auswahl ist zu komplex.", "es-ES": "La selección de PowerPoint es demasiado compleja.",
    },
    "Selection is too large. Select a smaller range.": {
        "zh-CN": "选择范围过大，请选择较小的区域。", "zh-TW": "選取範圍過大，請選擇較小區域。",
        "ja-JP": "選択範囲が大きすぎます。より小さい範囲を選択してください。", "ko-KR": "선택 범위가 너무 큽니다. 더 작은 범위를 선택하세요.",
        "ru-RU": "Выделение слишком велико. Выберите меньший диапазон.", "fr-FR": "La sélection est trop grande. Choisissez une plage plus petite.",
        "de-DE": "Auswahl zu groß. Wählen Sie einen kleineren Bereich.", "es-ES": "La selección es demasiado grande. Elige un rango menor.",
    },
    "Selection updates are busy. Select the range again.": {
        "zh-CN": "选择更新中，请重新选择范围。", "zh-TW": "選取更新中，請重新選擇範圍。",
        "ja-JP": "選択範囲の更新中です。範囲を再度選択してください。", "ko-KR": "선택 업데이트 중입니다. 범위를 다시 선택하세요.",
        "ru-RU": "Обновление выделения занято. Выберите диапазон снова.", "fr-FR": "Mise à jour de la sélection en cours. Sélectionnez à nouveau la plage.",
        "de-DE": "Auswahlaktualisierung läuft. Bereich erneut auswählen.", "es-ES": "Actualización de selección en curso. Vuelve a seleccionar el rango.",
    },
    "Unsupported PowerPoint selection.": {
        "zh-CN": "不支持的 PowerPoint 选择。", "zh-TW": "不支援的 PowerPoint 選取。",
        "ja-JP": "サポートされていない PowerPoint の選択です。", "ko-KR": "지원되지 않는 PowerPoint 선택입니다.",
        "ru-RU": "Неподдерживаемое выделение PowerPoint.", "fr-FR": "Sélection PowerPoint non prise en charge.",
        "de-DE": "Nicht unterstützte PowerPoint-Auswahl.", "es-ES": "Selección de PowerPoint no admitida.",
    },
    "Unsupported PowerPoint table selection.": {
        "zh-CN": "不支持的 PowerPoint 表格选择。", "zh-TW": "不支援的 PowerPoint 表格選取。",
        "ja-JP": "サポートされていない PowerPoint の表選択です。", "ko-KR": "지원되지 않는 PowerPoint 표 선택입니다.",
        "ru-RU": "Неподдерживаемое выделение таблицы PowerPoint.", "fr-FR": "Sélection de tableau PowerPoint non prise en charge.",
        "de-DE": "Nicht unterstützte PowerPoint-Tabellenauswahl.", "es-ES": "Selección de tabla de PowerPoint no admitida.",
    },
    "Applying your answer": {
        "zh-CN": "正在应用你的回答", "zh-TW": "正在套用你的回答", "ja-JP": "回答を適用中",
        "ko-KR": "답변 적용 중", "ru-RU": "Применение ответа",
        "fr-FR": "Application de votre réponse", "de-DE": "Antwort wird angewendet",
        "es-ES": "Aplicando tu respuesta",
    },
    "Choose one of your organization's templates.": {
        "zh-CN": "选择组织中的模板。", "zh-TW": "選擇組織中的範本。", "ja-JP": "組織のテンプレートを選択してください。",
        "ko-KR": "조직의 템플릿을 선택하세요.", "ru-RU": "Выберите шаблон организации.",
        "fr-FR": "Choisissez un modèle de votre organisation.", "de-DE": "Wählen Sie eine Vorlage Ihrer Organisation.",
        "es-ES": "Elige una plantilla de tu organización.",
    },
    "No parameters provided.": {
        "zh-CN": "未提供参数。", "zh-TW": "未提供參數。", "ja-JP": "パラメータが指定されていません。",
        "ko-KR": "매개변수가 제공되지 않았습니다.", "ru-RU": "Параметры не указаны.",
        "fr-FR": "Aucun paramètre fourni.", "de-DE": "Keine Parameter angegeben.",
        "es-ES": "No se proporcionaron parámetros.",
    },
    "No result returned.": {
        "zh-CN": "未返回结果。", "zh-TW": "未傳回結果。", "ja-JP": "結果が返されませんでした。",
        "ko-KR": "결과가 반환되지 않았습니다.", "ru-RU": "Результат не возвращён.",
        "fr-FR": "Aucun résultat renvoyé.", "de-DE": "Kein Ergebnis zurückgegeben.",
        "es-ES": "No se devolvió ningún resultado.",
    },
    "Received empty message.": {
        "zh-CN": "收到空消息。", "zh-TW": "收到空訊息。", "ja-JP": "空のメッセージを受信しました。",
        "ko-KR": "빈 메시지를 받았습니다.", "ru-RU": "Получено пустое сообщение.",
        "fr-FR": "Message vide reçu.", "de-DE": "Leere Nachricht empfangen.",
        "es-ES": "Se recibió un mensaje vacío.",
    },
    "Sending request failed.": {
        "zh-CN": "发送请求失败。", "zh-TW": "傳送要求失敗。", "ja-JP": "リクエストの送信に失敗しました。",
        "ko-KR": "요청 전송에 실패했습니다.", "ru-RU": "Не удалось отправить запрос.",
        "fr-FR": "Envoi de la requête échoué.", "de-DE": "Anfrage konnte nicht gesendet werden.",
        "es-ES": "Error al enviar la solicitud.",
    },
    "Sending notification failed.": {
        "zh-CN": "发送通知失败。", "zh-TW": "傳送通知失敗。", "ja-JP": "通知の送信に失敗しました。",
        "ko-KR": "알림 전송에 실패했습니다.", "ru-RU": "Не удалось отправить уведомление.",
        "fr-FR": "Envoi de la notification échoué.", "de-DE": "Benachrichtigung konnte nicht gesendet werden.",
        "es-ES": "Error al enviar la notificación.",
    },
    "Completion wait cancelled": {
        "zh-CN": "等待完成已取消", "zh-TW": "等待完成已取消", "ja-JP": "完了待機がキャンセルされました",
        "ko-KR": "완료 대기 취소됨", "ru-RU": "Ожидание завершения отменено",
        "fr-FR": "Attente d'achèvement annulée", "de-DE": "Abschlusswartezeit abgebrochen",
        "es-ES": "Espera de finalización cancelada",
    },
    "Connection is closed.": {
        "zh-CN": "连接已关闭", "zh-TW": "連線已關閉", "ja-JP": "接続が閉じられました",
        "ko-KR": "연결이 닫혔습니다", "ru-RU": "Соединение закрыто.",
        "fr-FR": "Connexion fermée.", "de-DE": "Verbindung geschlossen.",
        "es-ES": "Conexión cerrada.",
    },
    "Connection is disposed.": {
        "zh-CN": "连接已释放", "zh-TW": "連線已釋放", "ja-JP": "接続が破棄されました",
        "ko-KR": "연결이 해제되었습니다", "ru-RU": "Соединение освобождено.",
        "fr-FR": "Connexion libérée.", "de-DE": "Verbindung freigegeben.",
        "es-ES": "Conexión liberada.",
    },
    "Client not connected": {
        "zh-CN": "客户端未连接", "zh-TW": "用戶端未連線", "ja-JP": "クライアントが未接続です",
        "ko-KR": "클라이언트가 연결되지 않음", "ru-RU": "Клиент не подключён",
        "fr-FR": "Client non connecté", "de-DE": "Client nicht verbunden",
        "es-ES": "Cliente no conectado",
    },
    "Session is disconnected": {
        "zh-CN": "会话已断开", "zh-TW": "工作階段已中斷", "ja-JP": "セッションが切断されました",
        "ko-KR": "세션이 연결 해제됨", "ru-RU": "Сессия отключена",
        "fr-FR": "Session déconnectée", "de-DE": "Sitzung getrennt",
        "es-ES": "Sesión desconectada",
    },
    "Timeout connecting to CLI server": {
        "zh-CN": "连接 CLI 服务器超时", "zh-TW": "連線 CLI 伺服器逾時", "ja-JP": "CLI サーバーへの接続がタイムアウトしました",
        "ko-KR": "CLI 서버 연결 시간 초과", "ru-RU": "Тайм-аут подключения к серверу CLI",
        "fr-FR": "Délai de connexion au serveur CLI dépassé", "de-DE": "Zeitüberschreitung bei Verbindung zum CLI-Server",
        "es-ES": "Tiempo de espera al conectar con el servidor CLI",
    },
    "Memory store callback failed": {
        "zh-CN": "记忆存储回调失败", "zh-TW": "記憶儲存回呼失敗", "ja-JP": "メモリストアのコールバックに失敗しました",
        "ko-KR": "메모리 저장 콜백 실패", "ru-RU": "Сбой обратного вызова хранилища памяти",
        "fr-FR": "Échec du rappel du stockage mémoire", "de-DE": "Speicher-Rückruf fehlgeschlagen",
        "es-ES": "Error de devolución de llamada del almacenamiento de memoria",
    },
    "Autopilot request failed": {
        "zh-CN": "自动模式请求失败", "zh-TW": "自動模式要求失敗", "ja-JP": "自動操縦リクエストに失敗しました",
        "ko-KR": "자동 모드 요청 실패", "ru-RU": "Ошибка запроса автопилота",
        "fr-FR": "Échec de la requête autopilote", "de-DE": "Autopilot-Anfrage fehlgeschlagen",
        "es-ES": "Error en la solicitud de piloto automático",
    },
    "Request cancelled by runtime": {
        "zh-CN": "已被运行时取消", "zh-TW": "已由執行階段取消", "ja-JP": "ランタイムによりリクエストが取り消されました",
        "ko-KR": "런타임에 의해 요청 취소됨", "ru-RU": "Запрос отменён средой выполнения",
        "fr-FR": "Requête annulée par l'exécution", "de-DE": "Anfrage durch Laufzeit abgebrochen",
        "es-ES": "Solicitud cancelada por el entorno de ejecución",
    },
    "Get weather for a location": {
        "zh-CN": "查询指定地点天气", "zh-TW": "查詢指定地點天氣", "ja-JP": "指定場所の天気を取得",
        "ko-KR": "위치 날씨 조회", "ru-RU": "Получить погоду для места",
        "fr-FR": "Obtenir la météo d'un lieu", "de-DE": "Wetter für einen Ort abrufen",
        "es-ES": "Obtener el clima de una ubicación",
    },
    "Search the issues shown on the current page": {
        "zh-CN": "搜索当前页显示的议题", "zh-TW": "搜尋目前頁顯示的議題", "ja-JP": "現在のページに表示されている議題を検索",
        "ko-KR": "현재 페이지에 표시된 이슈 검색", "ru-RU": "Поиск задач на текущей странице",
        "fr-FR": "Rechercher les problèmes affichés sur la page actuelle", "de-DE": "Auf der aktuellen Seite gezeigte Probleme suchen",
        "es-ES": "Buscar las incidencias de la página actual",
    },
    "Write a very long story...": {
        "zh-CN": "写一个很长的故事……", "zh-TW": "寫一個很長的故事……", "ja-JP": "とても長い物語を書く……",
        "ko-KR": "아주 긴 이야기 쓰기……", "ru-RU": "Напишите очень длинную историю……",
        "fr-FR": "Écrire une très longue histoire……", "de-DE": "Schreibe eine sehr lange Geschichte……",
        "es-ES": "Escribe una historia muy larga……",
    },
}


def main() -> None:
    patch: dict[str, dict[str, str]] = {}
    for en, by_lang in ENTRIES.items():
        for lang, val in by_lang.items():
            patch.setdefault(lang, {})[en] = val
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(patch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"生成 {OUT}，共 {len(ENTRIES)} 条，语言 {list(patch)}")


if __name__ == "__main__":
    main()
