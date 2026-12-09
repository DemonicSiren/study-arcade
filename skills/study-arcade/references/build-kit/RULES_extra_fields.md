| drugs | unit level, only when medications are in scope | `[{"class":"ACE inhibitors","names":["lisinopril"],"action":"…","effects":["…"],"nursing":["…"],"teaching":["…"]}]` | Only `class` is required; leave `names` out when the profile allows classes only. Course material only. Feeds 💊 Drug cards and the "Which class?" game. |
| diagrams | unit level, optional | `[{"title":"Heart","img":"IMG:<path to slide picture>","labels":[{"x":5,"y":6.7,"w":30,"h":13.3,"label":"Left atrium"}]}]` | For labeled slide diagrams (heart, nephron, eye). Boxes are percentages of the image, x/y = top-left corner; make each box cover the printed label. Feeds 🏷️ Label the diagram. |

## Next Gen NCLEX items (optional, nursing presets)
Put them in `questions` or `nclex` beside single-answer questions, 3–6 per unit at most. Every one needs an `id`, `topic`, `e` and `think`. Shapes:
- `{"id":"12-q-91","type":"sata","q":"Which findings … Select all that apply.","choices":["…","…","…","…","…"],"a":[0,2,4]}`: 3–6 choices, `a` = indexes of every correct choice.
- `{"type":"order","q":"Put the actions in order.","items":["first","second","third","fourth"]}`: `items` written in the correct order; the page shuffles them.
- `{"type":"matrix","q":"For each finding, mark …","rows":["Crackles","JVD"],"cols":["Left HF","Right HF"],"a":[0,1]}`: `a[r]` = the correct column for row r.
- `{"type":"cloze","stem":"Complete the sentence.","q":"The nurse should first {1} and then {2}.","blanks":[["give oxygen","walk the client"],["get an ECG","send home"]],"a":[0,0]}`: `{n}` placeholders are 1-based.
- `{"type":"highlight","q":"Highlight the findings that need follow-up.","parts":["Client is 58.","Pain 8/10 at rest.","BP 82/50."],"a":[1,2]}`: `parts` = the passage split into tappable phrases.
They are scored with partial credit (+/−) and stay out of the Mock Exam.
