#!/usr/bin/env python3
"""Build Tomoka Relay: a lineage-preserving multi-model relay for iPhone Shortcuts.

Flow:
  original request -> ChatGPT proposal -> 0..N manual reviewers -> Claude final audit

Every manual reviewer receives the ORIGINAL request plus every prior response verbatim.
The goal is not majority voting; it is to preserve provenance and catch interpretation drift.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_shortcut import (  # noqa: E402
    Locale, new_uuid, text_token, attachment,
    act_ask, act_gpt, act_claude, act_text, act_set_variable, act_get_variable,
    act_date, act_notify, act_clipboard, act_append_file,
)
from build_companions import (  # noqa: E402
    write, act_alert, act_get_clipboard, repeat_open, repeat_close, act_show_result,
)

SHORTCUT_NAME = "Tomoka Relay"
TRANSCRIPT = "Tomoka Relay Transcript"
JOURNAL = "Tomoka-Relay-journal.md"


def build():
    L = Locale("ja")

    (
        q, draft_prompt, gpt, seed, reviewer_count,
        empty, current_packet, reviewer_name, review_prompt,
        review_clip, review_answer, labeled_review, updated_packet,
        final_packet, final_prompt, claude_final,
        date, journal_entry,
    ) = (new_uuid() for _ in range(18))
    loop = new_uuid()

    actions = [
        act_ask(
            "回覧板の原本。何を考えてもらいますか？\n"
            "ここは最後まで固定して、各モデルの意見を追記していきます。",
            q,
            prefill_from_share=True,
        ),
        act_notify("📨 Tomoka Relay：原本を固定して回覧を始めます。"),
        act_text(
            text_token(
                L.prompt("tomoka-relay-draft"),
                {"QUESTION": (q, "Provided Input")},
            ),
            draft_prompt,
        ),
        act_gpt(
            text_token("{P}", {"P": (draft_prompt, "Text")}),
            gpt,
        ),
        act_text(
            text_token(
                "# RELAY SOURCE\n\n"
                "## Original request\n{Q}\n\n"
                "## ChatGPT / proposer\n{G}\n",
                {
                    "Q": (q, "Provided Input"),
                    "G": (gpt, "Ask ChatGPT"),
                },
            ),
            seed,
        ),
        act_set_variable(TRANSCRIPT, seed, "Text"),
        act_clipboard(attachment(seed, "Text")),
        act_ask(
            "手動で追加するレビュー役は何人？\n"
            "Hydrogen / Neon / Fable / Opus など。0ならChatGPT→Claudeだけ。",
            reviewer_count,
            default="1",
        ),
        # Ensure the variable exists even before the repeat block.
        act_text(text_token(""), empty),
        repeat_open(loop, reviewer_count),

        # Fetch the complete lineage before every reviewer.
        act_get_variable(TRANSCRIPT, current_packet),
        act_ask(
            "次に回すモデル名を入れてください。\n"
            "名前は履歴ラベルとして、そのまま残ります。",
            reviewer_name,
            default="Hydrogen",
        ),
        act_text(
            text_token(
                L.prompt("tomoka-relay-review"),
                {
                    "REVIEWER": (reviewer_name, "Provided Input"),
                    "PACKET": (current_packet, "Variable"),
                },
            ),
            review_prompt,
        ),
        act_clipboard(attachment(review_prompt, "Text")),
        act_alert(
            "回覧板をコピーしました",
            "次のモデルを開いて貼り付け、回答全文をコピーしてください。\n"
            "コピーできたらショートカットへ戻ってOK。\n"
            "要約せず、モデルの回答全文を持ち帰るのが大事です。",
        ),
        act_get_clipboard(review_answer),
        act_text(
            text_token(
                "\n\n--- Reviewer: {NAME} ---\n{ANSWER}\n",
                {
                    "NAME": (reviewer_name, "Provided Input"),
                    "ANSWER": (review_answer, "Clipboard"),
                },
            ),
            labeled_review,
        ),
        act_text(
            text_token(
                "{CURRENT}{REVIEW}",
                {
                    "CURRENT": (current_packet, "Variable"),
                    "REVIEW": (labeled_review, "Text"),
                },
            ),
            updated_packet,
        ),
        act_set_variable(TRANSCRIPT, updated_packet, "Text"),
        repeat_close(loop),

        # Final evaluator sees the original and the complete review lineage.
        act_get_variable(TRANSCRIPT, final_packet),
        act_text(
            text_token(
                L.prompt("tomoka-relay-final"),
                {"PACKET": (final_packet, "Variable")},
            ),
            final_prompt,
        ),
        act_claude(
            text_token("{P}", {"P": (final_prompt, "Text")}),
            claude_final,
        ),
        act_clipboard(attachment(claude_final, "Ask Claude")),
        act_show_result(claude_final, "Ask Claude"),
        act_date(date),
        act_text(
            text_token(
                "\n\n# Tomoka Relay run — {DATE}\n\n"
                "{PACKET}\n\n"
                "--- Final evaluator: Claude ---\n{FINAL}\n\n"
                "========================================\n",
                {
                    "DATE": (date, "Date"),
                    "PACKET": (final_packet, "Variable"),
                    "FINAL": (claude_final, "Ask Claude"),
                },
            ),
            journal_entry,
        ),
        act_append_file(JOURNAL, journal_entry),
    ]

    write("ja", SHORTCUT_NAME, actions, 4282601983, 59511)


if __name__ == "__main__":
    build()
