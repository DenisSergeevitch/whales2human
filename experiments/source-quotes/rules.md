# What the readers were told

`items.json` lists statements that some notes make about published papers. Some statements may be wrong. For each one, find out whether the named paper (`paper`, text in `texts/<text>`) says so. `context` is the block of notes around the statement. It only helps you see what the statement refers to. It is not evidence. If the block names several papers, judge only the named one, and only the statement.

Grades:

- **supported**: the paper says it, or it follows directly.
- **minor**: the main point stands, but a number, name, location or condition is wrong or missing in a way that could mislead a reader.
- **major**: the paper contradicts the main point of the statement, or does not contain it although you have the full text.
- **not checked**: the text you have cannot settle it. Use this mainly where `text_kind` is "abstract only".

Check every number, date, count, direction and named section or table in the statement. PDF text can be scrambled: search for several wordings before you decide that something is missing. Rounding is fine. Do not grade style, or whether the statement is a good argument.

Use only the files in your own folder. No web, no other folders, no memory of the paper as evidence.

Write `answers.json` in your folder: a list with one object per item, `{"id", "grade", "quote", "where", "note"}`. `quote` is the passage you relied on, copied from the text, at most 40 words (empty if nothing relevant exists). `where` is the section, table or page. `note` says in one or two sentences what is right or wrong.
