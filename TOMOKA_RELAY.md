# Tomoka Relay

Fork-specific prototype for an iPhone relay that preserves the chain of interpretation instead of reducing it to a final summary.

## Flow

1. The original request is fixed as the source.
2. ChatGPT produces the first proposal through its published Shortcuts action.
3. Zero or more manual reviewers are added. Before each reviewer, the shortcut copies a packet containing the original request and every prior response verbatim.
4. The user pastes that packet into Hydrogen, Neon, Fable, Opus, or another model, copies the full answer, and returns to Shortcuts.
5. The shortcut appends the answer with the reviewer name as provenance.
6. Claude receives the complete lineage and performs a final drift audit and recommendation.
7. The complete packet plus the final evaluation is appended to `Tomoka-Relay-journal.md` in iCloud Drive.

## Why it differs from Poly Multi

Poly Multi collects several answers and merges them. Tomoka Relay is sequential: every later reviewer can inspect how the previous reviewer interpreted the same fixed source.

The design goal is to catch "cat became dog" failures: a small reinterpretation at one hop becoming an unquestioned premise later.

## Current limitations

- ChatGPT's published iOS Shortcuts action is configured as `Auto` by the upstream project. This prototype does not select Medium/High reasoning effort.
- Claude uses the Claude app's published Shortcuts action; model choice follows what the app/action exposes.
- Extra reviewers are manual clipboard hops. This is deliberate for the prototype so Hydrogen/Neon/etc. can be swapped without API keys.
- The final evaluator is Claude in v0.1. A later version can make the final seat swappable.
- This has not yet been run end-to-end on the user's iPhone.
- Building/signing from source requires macOS and Apple's `shortcuts sign` CLI.

## Build

On macOS:

```bash
./tools/build_tomoka_relay.sh
```

The signed shortcut is written to:

```
dist/ja/Tomoka Relay.shortcut
```

## Next tuning targets

- Optional blind-first read before a reviewer sees prior opinions.
- Named reviewer presets (Hydrogen / Neon / Fable / Opus).
- Swappable final evaluator.
- A stop/continue gate after each review.
- Detect an unchanged clipboard so the relay cannot accidentally append its own prompt as a review.
