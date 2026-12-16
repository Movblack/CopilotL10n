# -*- coding: utf-8 -*-
"""生成第四批八语增量对照表 work/patch_20261216_d.json。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "patch_20261216_d.json"

ENTRIES: dict[str, dict[str, str]] = {
    "Add a bulleted list": {
        "zh-CN": "添加项目符号列表", "zh-TW": "新增項目符號清單", "ja-JP": "箇条書きを追加",
        "ko-KR": "불렛 목록 추가", "ru-RU": "Добавить маркированный список",
        "fr-FR": "Ajouter une liste à puces", "de-DE": "Aufzählung hinzufügen",
        "es-ES": "Añadir lista con viñetas",
    },
    "Add a comment or review vote.": {
        "zh-CN": "添加评论或评审投票。", "zh-TW": "新增評論或評審投票。", "ja-JP": "コメントまたはレビュー投票を追加。",
        "ko-KR": "댓글 또는 리뷰 투표 추가.", "ru-RU": "Добавить комментарий или оценку.",
        "fr-FR": "Ajouter un commentaire ou un vote de revue.", "de-DE": "Kommentar oder Rezensionsbewertung hinzufügen.",
        "es-ES": "Añadir comentario o voto de revisión.",
    },
    "Add a numbered list": {
        "zh-CN": "添加编号列表", "zh-TW": "新增編號清單", "ja-JP": "番号付きリストを追加",
        "ko-KR": "번호 목록 추가", "ru-RU": "Добавить нумерованный список",
        "fr-FR": "Ajouter une liste numérotée", "de-DE": "Nummerierte Liste hinzufügen",
        "es-ES": "Añadir lista numerada",
    },
    "Add a task list": {
        "zh-CN": "添加任务列表", "zh-TW": "新增工作清單", "ja-JP": "タスクリストを追加",
        "ko-KR": "작업 목록 추가", "ru-RU": "Добавить список задач",
        "fr-FR": "Ajouter une liste de tâches", "de-DE": "Aufgabenliste hinzufügen",
        "es-ES": "Añadir lista de tareas",
    },
    "Choose a Microsoft account": {
        "zh-CN": "选择 Microsoft 账户", "zh-TW": "選擇 Microsoft 帳戶", "ja-JP": "Microsoft アカウントを選択",
        "ko-KR": "Microsoft 계정 선택", "ru-RU": "Выберите учётную запись Microsoft",
        "fr-FR": "Choisir un compte Microsoft", "de-DE": "Microsoft-Konto wählen",
        "es-ES": "Elige una cuenta de Microsoft",
    },
    "Choose a Microsoft account first.": {
        "zh-CN": "请先选择 Microsoft 账户。", "zh-TW": "請先選擇 Microsoft 帳戶。", "ja-JP": "まず Microsoft アカウントを選択してください。",
        "ko-KR": "먼저 Microsoft 계정을 선택하세요.", "ru-RU": "Сначала выберите учётную запись Microsoft.",
        "fr-FR": "Choisissez d'abord un compte Microsoft.", "de-DE": "Wählen Sie zuerst ein Microsoft-Konto.",
        "es-ES": "Elige primero una cuenta de Microsoft.",
    },
    "Choose a Microsoft account.": {
        "zh-CN": "选择 Microsoft 账户。", "zh-TW": "選擇 Microsoft 帳戶。", "ja-JP": "Microsoft アカウントを選択してください。",
        "ko-KR": "Microsoft 계정을 선택하세요.", "ru-RU": "Выберите учётную запись Microsoft.",
        "fr-FR": "Choisissez un compte Microsoft.", "de-DE": "Wählen Sie ein Microsoft-Konto.",
        "es-ES": "Elige una cuenta de Microsoft.",
    },
    "Choose a current Microsoft account.": {
        "zh-CN": "选择当前 Microsoft 账户。", "zh-TW": "選擇目前 Microsoft 帳戶。", "ja-JP": "現在の Microsoft アカウントを選択",
        "ko-KR": "현재 Microsoft 계정 선택", "ru-RU": "Выберите текущую учётную запись Microsoft.",
        "fr-FR": "Choisir le compte Microsoft actuel.", "de-DE": "Aktuelles Microsoft-Konto wählen.",
        "es-ES": "Elige la cuenta Microsoft actual.",
    },
    "Choose a current pull request view.": {
        "zh-CN": "选择当前拉取请求视图。", "zh-TW": "選擇目前拉取請求檢視。", "ja-JP": "現在のプルリクエストビューを選択",
        "ko-KR": "현재 풀 리퀘스트 보기 선택", "ru-RU": "Выберите текущий вид запроса.",
        "fr-FR": "Choisir la vue actuelle de la demande.", "de-DE": "Aktuelle Pull-Request-Ansicht wählen.",
        "es-ES": "Elige la vista actual de la solicitud.",
    },
    "Choose a project first.": {
        "zh-CN": "请先选择项目。", "zh-TW": "請先選擇專案。", "ja-JP": "まずプロジェクトを選択してください。",
        "ko-KR": "먼저 프로젝트를 선택하세요.", "ru-RU": "Сначала выберите проект.",
        "fr-FR": "Choisissez d'abord un projet.", "de-DE": "Wählen Sie zuerst ein Projekt.",
        "es-ES": "Elige primero un proyecto.",
    },
    "Choose a repository from the list.": {
        "zh-CN": "从列表中选择仓库。", "zh-TW": "從清單中選擇存放庫。", "ja-JP": "リストからリポジトリを選択",
        "ko-KR": "목록에서 리포지토리 선택", "ru-RU": "Выберите репозиторий из списка.",
        "fr-FR": "Choisir un dépôt dans la liste.", "de-DE": "Repository aus der Liste wählen.",
        "es-ES": "Elige un repositorio de la lista.",
    },
    "Choose an available Microsoft account.": {
        "zh-CN": "选择可用的 Microsoft 账户。", "zh-TW": "選擇可用的 Microsoft 帳戶。", "ja-JP": "利用可能な Microsoft アカウントを選択",
        "ko-KR": "사용 가능한 Microsoft 계정 선택", "ru-RU": "Выберите доступную учётную запись Microsoft.",
        "fr-FR": "Choisir un compte Microsoft disponible.", "de-DE": "Verfügbares Microsoft-Konto wählen.",
        "es-ES": "Elige una cuenta Microsoft disponible.",
    },
    "Choose an organization first.": {
        "zh-CN": "请先选择组织。", "zh-TW": "請先選擇組織。", "ja-JP": "まず組織を選択してください。",
        "ko-KR": "먼저 조직을 선택하세요.", "ru-RU": "Сначала выберите организацию.",
        "fr-FR": "Choisissez d'abord une organisation.", "de-DE": "Wählen Sie zuerst eine Organisation.",
        "es-ES": "Elige primero una organización.",
    },
    "Choose the organization and project first.": {
        "zh-CN": "请先选择组织和项目。", "zh-TW": "請先選擇組織和專案。", "ja-JP": "まず組織とプロジェクトを選択してください。",
        "ko-KR": "먼저 조직과 프로젝트를 선택하세요.", "ru-RU": "Сначала выберите организацию и проект.",
        "fr-FR": "Choisissez d'abord l'organisation et le projet.", "de-DE": "Wählen Sie zuerst Organisation und Projekt.",
        "es-ES": "Elige primero la organización y el proyecto.",
    },
    "Choose a credential-free dev.azure.com repository URL.": {
        "zh-CN": "选择无需凭据的 dev.azure.com 仓库 URL。", "zh-TW": "選擇無需憑證的 dev.azure.com 存放庫 URL。",
        "ja-JP": "認証情報不要の dev.azure.com リポジトリ URL を選択", "ko-KR": "자격 증명 없는 dev.azure.com 리포지토리 URL 선택",
        "ru-RU": "Выберите URL репозитория dev.azure.com без учётных данных.", "fr-FR": "Choisir l'URL de dépôt dev.azure.com sans identifiants.",
        "de-DE": "Wählen Sie eine URL für ein dev.azure.com-Repository ohne Anmeldedaten.", "es-ES": "Elige una URL de repositorio dev.azure.com sin credenciales.",
    },
    "Copy PR URL": {
        "zh-CN": "复制 PR 链接", "zh-TW": "複製 PR 連結", "ja-JP": "PR の URL をコピー",
        "ko-KR": "PR URL 복사", "ru-RU": "Скопировать URL PR",
        "fr-FR": "Copier l'URL de la PR", "de-DE": "PR-URL kopieren",
        "es-ES": "Copiar URL del PR",
    },
    "Delete source branch after merging": {
        "zh-CN": "合并后删除源分支", "zh-TW": "合併後刪除源分支", "ja-JP": "マージ後にソースブランチを削除",
        "ko-KR": "병합 후 소스 분기 삭제", "ru-RU": "Удалить исходную ветвь после слияния",
        "fr-FR": "Supprimer la branche source après la fusion", "de-DE": "Quell-Branch nach dem Zusammenführen löschen",
        "es-ES": "Eliminar rama de origen tras la fusión",
    },
    "Enter a pull request title.": {
        "zh-CN": "输入拉取请求标题。", "zh-TW": "輸入拉取請求標題。", "ja-JP": "プルリクエストのタイトルを入力してください。",
        "ko-KR": "풀 리퀘스트 제목을 입력하세요.", "ru-RU": "Введите заголовок запроса.",
        "fr-FR": "Saisissez le titre de la demande.", "de-DE": "Geben Sie den Titel des Pull-Requests ein.",
        "es-ES": "Introduce el título de la solicitud.",
    },
    "Enter a title or description.": {
        "zh-CN": "输入标题或描述。", "zh-TW": "輸入標題或描述。", "ja-JP": "タイトルまたは説明を入力してください。",
        "ko-KR": "제목 또는 설명을 입력하세요.", "ru-RU": "Введите заголовок или описание.",
        "fr-FR": "Saisissez un titre ou une description.", "de-DE": "Geben Sie einen Titel oder eine Beschreibung ein.",
        "es-ES": "Introduce un título o una descripción.",
    },
    "Enter valid text for this action.": {
        "zh-CN": "为此操作输入有效文本。", "zh-TW": "為此操作輸入有效文字。", "ja-JP": "この操作に有効なテキストを入力してください。",
        "ko-KR": "이 작업에 유효한 텍스트를 입력하세요.", "ru-RU": "Введите допустимый текст для этого действия.",
        "fr-FR": "Saisissez un texte valide pour cette action.", "de-DE": "Gültigen Text für diese Aktion eingeben.",
        "es-ES": "Introduce un texto válido para esta acción.",
    },
    "Mark as draft": {
        "zh-CN": "标记为草稿", "zh-TW": "標記為草稿", "ja-JP": "下書きとしてマーク",
        "ko-KR": "초안으로 표시", "ru-RU": "Пометить как черновик",
        "fr-FR": "Marquer comme brouillon", "de-DE": "Als Entwurf markieren",
        "es-ES": "Marcar como borrador",
    },
    "Refresh was cancelled. Try again.": {
        "zh-CN": "刷新已取消，请重试。", "zh-TW": "重新整理已取消，請重試。", "ja-JP": "更新がキャンセルされました。再試行してください。",
        "ko-KR": "새로고침이 취소되었습니다. 다시 시도하세요.", "ru-RU": "Обновление отменено. Повторите попытку.",
        "fr-FR": "Actualisation annulée. Réessayez.", "de-DE": "Aktualisierung abgebrochen. Erneut versuchen.",
        "es-ES": "Actualización cancelada. Vuelve a intentarlo.",
    },
    "Reload the page before changing selection.": {
        "zh-CN": "更改选择前请重新加载页面。", "zh-TW": "變更選擇前請重新載入頁面。", "ja-JP": "選択を変更する前にページを再読み込みしてください。",
        "ko-KR": "선택을 변경하기 전에 페이지를 다시 로드하세요.", "ru-RU": "Перезагрузите страницу перед изменением выбора.",
        "fr-FR": "Rechargez la page avant de modifier la sélection.", "de-DE": "Seite vor Auswahländerung neu laden.",
        "es-ES": "Recarga la página antes de cambiar la selección.",
    },
    "Reload the picker to continue.": {
        "zh-CN": "重新加载选择器以继续。", "zh-TW": "重新載入選擇器以繼續。", "ja-JP": "続行するにはセレクタを再読み込みしてください。",
        "ko-KR": "계속하려면 선택기를 다시 로드하세요.", "ru-RU": "Перезагрузите выбор, чтобы продолжить.",
        "fr-FR": "Rechargez le sélecteur pour continuer.", "de-DE": "Laden Sie den Auswahlbildschirm neu, um fortzufahren.",
        "es-ES": "Recarga el selector para continuar.",
    },
    "Remove your current pull request vote": {
        "zh-CN": "移除当前拉取请求投票", "zh-TW": "移除目前拉取請求投票", "ja-JP": "現在のプルリクエスト投票を削除",
        "ko-KR": "현재 풀 리퀘스트 투표 삭제", "ru-RU": "Снять текущую оценку запроса",
        "fr-FR": "Retirer votre vote actuel sur la demande", "de-DE": "Aktuelle Bewertung des Pull-Requests entfernen",
        "es-ES": "Eliminar tu voto actual de la solicitud",
    },
    "Reply acknowledgement was not confirmed.": {
        "zh-CN": "回复确认未生效。", "zh-TW": "回覆確認未生效。", "ja-JP": "返信の確認が取れませんでした。",
        "ko-KR": "답변 확인이 되지 않았습니다.", "ru-RU": "Подтверждение ответа не получено.",
        "fr-FR": "La confirmation de la réponse n'a pas été validée.", "de-DE": "Antwortbestätigung wurde nicht bestätigt.",
        "es-ES": "La confirmación de la respuesta no se ha validado.",
    },
    "Retry code preview": {
        "zh-CN": "重试代码预览", "zh-TW": "重試程式碼預覽", "ja-JP": "コードプレビューを再試行",
        "ko-KR": "코드 미리보기 재시도", "ru-RU": "Повторить предварительный просмотр кода",
        "fr-FR": "Réessayer l'aperçu du code", "de-DE": "Codevorschau erneut versuchen",
        "es-ES": "Reintentar vista previa del código",
    },
    "Retry limit reached": {
        "zh-CN": "已达重试上限", "zh-TW": "已達重試上限", "ja-JP": "再試行回数の上限に達しました",
        "ko-KR": "재시도 한도에 도달했습니다", "ru-RU": "Достигнут предел повторов",
        "fr-FR": "Limite de tentatives atteint", "de-DE": "Wiederholungslimit erreicht",
        "es-ES": "Límite de reintentos alcanzado",
    },
    "Review state saved in this canvas.": {
        "zh-CN": "评审状态已保存到此画布。", "zh-TW": "評審狀態已儲存到此畫布。", "ja-JP": "レビュー状態をこのキャンバスに保存しました。",
        "ko-KR": "리뷰 상태가 이 캔버스에 저장되었습니다.", "ru-RU": "Состояние обзора сохранено на этом холсте.",
        "fr-FR": "L'état de la revue est enregistré dans ce canevas.", "de-DE": "Rezensionsstatus wurde in dieser Fläche gespeichert.",
        "es-ES": "El estado de la revisión se guarda en este lienzo.",
    },
    "Search by title or ID": {
        "zh-CN": "按标题或 ID 搜索", "zh-TW": "依標題或 ID 搜尋", "ja-JP": "タイトルまたは ID で検索",
        "ko-KR": "제목 또는 ID로 검색", "ru-RU": "Поиск по заголовку или ID",
        "fr-FR": "Rechercher par titre ou ID", "de-DE": "Nach Titel oder ID suchen",
        "es-ES": "Buscar por título o ID",
    },
    "Search was replaced": {
        "zh-CN": "搜索已被替换", "zh-TW": "搜尋已被取代", "ja-JP": "検索が置き換えられました",
        "ko-KR": "검색이 대체되었습니다", "ru-RU": "Поиск заменён",
        "fr-FR": "La recherche a été remplacée", "de-DE": "Suche wurde ersetzt",
        "es-ES": "La búsqueda se ha sustituido",
    },
    "Select a pull request action.": {
        "zh-CN": "选择拉取请求操作。", "zh-TW": "選擇拉取請求操作。", "ja-JP": "プルリクエスト操作を選択してください。",
        "ko-KR": "풀 리퀘스트 작업을 선택하세요.", "ru-RU": "Выберите действие с запросом.",
        "fr-FR": "Sélectionnez une action de la demande.", "de-DE": "Wählen Sie eine Pull-Request-Aktion.",
        "es-ES": "Selecciona una acción de la solicitud.",
    },
    "Select a supported review vote.": {
        "zh-CN": "选择支持的评审投票。", "zh-TW": "選擇支援的評審投票。", "ja-JP": "対応するレビュー投票を選択してください。",
        "ko-KR": "지원되는 리뷰 투표를 선택하세요.", "ru-RU": "Выберите допустимую оценку обзора.",
        "fr-FR": "Sélectionnez un vote de revue pris en charge.", "de-DE": "Wählen Sie eine unterstützte Rezensionsbewertung.",
        "es-ES": "Selecciona un voto de revisión admitido.",
    },
    "Select a supported thread status.": {
        "zh-CN": "选择支持的线程状态。", "zh-TW": "選擇支援的執行緒狀態。", "ja-JP": "対応するスレッド状態を選択してください。",
        "ko-KR": "지원되는 스레드 상태를 선택하세요.", "ru-RU": "Выберите допустимый статус цепочки.",
        "fr-FR": "Sélectionnez un statut de fil pris en charge.", "de-DE": "Wählen Sie einen unterstützten Thread-Status.",
        "es-ES": "Selecciona un estado de hilo admitido.",
    },
    "Select all that apply": {
        "zh-CN": "选择所有适用项", "zh-TW": "選擇所有適用項目", "ja-JP": "該当するすべてを選択",
        "ko-KR": "해당하는 모든 항목 선택", "ru-RU": "Выберите все подходящие",
        "fr-FR": "Sélectionnez toutes les options applicables", "de-DE": "Zutreffendes auswählen",
        "es-ES": "Selecciona todo lo que aplique",
    },
    "Select current unresolved comments.": {
        "zh-CN": "选择当前未解决的评论。", "zh-TW": "選擇目前未解決的評論。", "ja-JP": "未解決のコメントを選択してください。",
        "ko-KR": "현재 해결되지 않은 댓글을 선택하세요.", "ru-RU": "Выберите текущие неразрешённые комментарии.",
        "fr-FR": "Sélectionnez les commentaires non résolus actuels.", "de-DE": "Aktive ungelöste Kommentare auswählen.",
        "es-ES": "Selecciona los comentarios no resueltos actuales.",
    },
    "Select draft or ready for review.": {
        "zh-CN": "选择草稿或待评审状态。", "zh-TW": "選擇草稿或待評審狀態。", "ja-JP": "下書きまたはレビュー準備完了を選択",
        "ko-KR": "초안 또는 검토 준비 상태 선택", "ru-RU": "Выберите черновик или готовность к обзору.",
        "fr-FR": "Choisissez brouillon ou prêt pour la revue.", "de-DE": "Entwurf oder bereit zur Prüfung wählen.",
        "es-ES": "Elige borrador o listo para revisar.",
    },
    "Select required or optional.": {
        "zh-CN": "选择必需或可选。", "zh-TW": "選擇必要或可選。", "ja-JP": "必須または任意を選択",
        "ko-KR": "필수 또는 선택 사항 선택", "ru-RU": "Выберите обязательный или необязательный.",
        "fr-FR": "Choisissez obligatoire ou facultatif.", "de-DE": "Pflicht oder optional wählen.",
        "es-ES": "Elige obligatorio u opcional.",
    },
    "Select up to 10 visible comments.": {
        "zh-CN": "最多选择 10 条可见评论。", "zh-TW": "最多選擇 10 則可見評論。", "ja-JP": "表示中のコメントを最大 10 件選択",
        "ko-KR": "최대 10개의 보이는 댓글 선택", "ru-RU": "Выберите не более 10 видимых комментариев.",
        "fr-FR": "Sélectionnez jusqu'à 10 commentaires visibles.", "de-DE": "Wählen Sie bis zu 10 sichtbare Kommentare.",
        "es-ES": "Selecciona hasta 10 comentarios visibles.",
    },
    "Select visible comments.": {
        "zh-CN": "选择可见评论。", "zh-TW": "選擇可見評論。", "ja-JP": "表示中のコメントを選択",
        "ko-KR": "보이는 댓글 선택", "ru-RU": "Выберите видимые комментарии.",
        "fr-FR": "Sélectionnez les commentaires visibles.", "de-DE": "Sichtbare Kommentare auswählen.",
        "es-ES": "Selecciona los comentarios visibles.",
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
