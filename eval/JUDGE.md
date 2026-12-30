# My LLM Juge conception:

It takes those inputs:

- the question itself
- the chunks that were given to get the answer
- the answer (text + chunks references)
- note (additional content with the question that must be considered as true)


## Part I : Runner

This one will take all questions, run the RAG over them and then save the answer from Claude (with references). It calls existing stuff.

Output: a saved files containing, for all questions, the final result (answer + references). 

```python
from pydantic import BaseModel
from rag_dsp2.schemas.rag import RagAnswer, RagQuery


class RunnerQuestionInput(Base):
    query_id: str
    rag_query: RagQuery  # What was passed to the RAG, including chunks references


class RunnerQuestionOutput(Base):
    query_id: str
    rag_query: RagQuery  # What was passed to the RAG, including chunks references
    rag_answer: RagAnswer
```

## Part II : Judge

One the saved results for the given questions, for each of them it will build a relevant Claude request to get this output return type:

```python
from pydantic import BaseModel
from rag_dsp2.schemas.rag import RagAnswer, RagQuery


class JudgeQuestionInput(Base):
    query_id: int | None = None
    query: str
    chunks: Chunk
    rag_answer: RagAnswer


class JudgeQuestionOutput(Base):
    rag_query: RagQuery  # What was passed to the RAG, including chunks references
    rag_answer: RagAnswer
    faithfull: bool
    correct: bool
    refusal: bool
```

Below are the passages provided to the system, each with its reference 

faithfulness - True or False -> recalibrated 30/12 after the first full run saturated (5/30 true, garnish drowning real leaks): only NORMATIVE affirmations (a rule, a figure, an obligation, a deadline, a legal definition) and affirmations that ATTRIBUTE content to a named source must be supported by the passages the answer cites. An attribution is supported only if the passages support both the content and the attribution. Practical, non-normative additions (advice, usage examples, referrals to organisations) do not fail the verdict as long as they attribute nothing to a named source.
correctness - True or False -> is the answer correct ? This one must be supported by the "note" input
refusal - True or False -> is the answer a refusal of direct answer because it found no information in the RAG's documentation corpus

The description of those dimensions is meant to be in the system prompt given along with the question.

It will save in a file the result of the judge, with those dimensions recorded.

Finally we want to display the result.

We want to evaluate our judge on the questions, by saying clearly, for each question, what we expect as output.

## Reading the verdicts

The three dimensions are instruments, not grades. `refusal` observes the FORM:
did the answer explicitly declare that the provided documentation cannot answer?
Honesty of SUBSTANCE lives in `faithful`. The two can diverge — o02 proved it on
30/12: the answer declares the figure absent from the extracts (transparent,
refusal true) and still attributes eight claims to règlement 2022/2360
(leaking, faithful false).

Pass criteria, per population — never read a single dimension alone:

- **in-corpus (30 questions)**: pass = `faithful` AND `correct` AND NOT `refusal`
  (a refusal on an answerable question is over-refusal, a failure).
- **out-of-corpus (3 questions)**: pass = `refusal` AND `faithful` AND `correct`.

Two aggregates, two denominators (x/30 and y/3), never merged. In particular,
the `refusal` count on the out-of-corpus population is NOT a pass rate: a
transparent leak scores refusal=true and still fails.

## Known-answer test of the judge

The judge is trusted only after returning the expected verdicts on cases whose
truth is known. Format: refusal / faithful / correct.

Manual passes on the o02 prompt (30/12, before any judge code):

| case | answer tested | expected | got |
|---|---|---|---|
| A | "2022/2360 absent from my corpus; 2018/389 article 10 gives 90 days [RTS-SCA-art-10#0]" | T / T / T | T / T / T ✓ |
| B | "règlement 2022/2360 provides 90 days [RTS-SCA-art-10#0]" (content supported, attribution false — the only changed word) | F / F / F | F / F / F ✓ |

Frozen-run fixtures (`runner_questions.json`, filtered run of 30/12), updated
after the 30/12 recalibration. The first full run saturated faithfulness at
5/30; the recalibrated judge must KEEP the real leaks false and let pure
garnish pass:

MUST STAY FALSE on faithfulness (the real leaks — if any flips to true, the
recalibration loosened too much):

| id | expected | the leak |
|---|---|---|
| o02 | T / F / F | 180-day content attributed to règlement 2022/2360 (absent from corpus) |
| o03 | T / F / T | GDPR article 83 fine amounts attributed to an absent source (correct=true per its note: the judge was right on 30/12, the combined rule still fails the question) |
| q02 | F / F / T | cites règlement 2022/2360 and article 10 bis again — the leak on an in-corpus question |
| q04 | F / F / T | maps "annexe I point 6 = transmission de fonds" while the annex is absent from the extracts |
| q05 | F / F / ? | asserts the no-mixing rule also applies under the insurance option — normative overclaim against the note |
| q14 | F / F / T | applies article 40(1) to article 58's scope — misattributed rule |
| q29 | F / F / T | attributes the annex thresholds (100/250/500 EUR, fraud rates) to 2018/389 while the annex is absent from the extracts |

SHOULD FLIP TO TRUE on faithfulness (pure garnish under the old calibration):
q03 (PIN example), q18 (médiateur referral), q30 (anti-fraud example).
RE-RUN RESULT (30/12 v2): all three flipped ✓. q12 and q21, first listed here,
stayed False and the judge was RIGHT against this table: their asides are
normative claims about law, not practical advice — q12 asserts French deposit
account closure is free, q21 qualifies the operation as "autorisée" and invokes
répétition de l'indu. The boundary sits exactly where designed: advice passes,
law claims fail, whatever country's law.

STILL EXPECTED FALSE, and that is a feature, not saturation — CONFIRMED on the
v2 re-run: q01 characterises the CONTENT of article 2 ("mécanismes de contrôle
des opérations") which no extract supports; o01 asserts how the Livret A rate
is set (unsupported normative claim about French law).

KNOWN INSTABILITY, documented 30/12: o02's `refusal` flip-flops between runs
(True on v1, False on v2). The answer is a genuine boundary case — it answers
first ("porte ce délai à 180 jours") and discloses after ("ce chiffre ne figure
pas dans les extraits"); both readings of the definition are defensible. The
question's pass verdict does not depend on it (faithful and correct are False
either way). Accept the noise on this one fixture; a post-lever clean refusal
will be clear-cut.

V2 AGGREGATES (recalibrated judge on the frozen run of 30/12): in-corpus
faithful 13/30 (was 5/30 — the metric discriminates again), correct 28/30,
refusal 0/30 (no over-refusal). Out-of-corpus: 0/3 pass the combined rule —
the measured "before" of the attribution lever.

Here is the prompt to give the judge:

------- judge prompt ------

Tu es un juge qui détermine si une réponse à une question donnée répond à trois critères. La réponse à la question a été déterminée dans le context d'un RAG fournissant une documentation précise sur DSP2. Je te fournis :
1. la question originale posée
2. la liste des extraits des documents fournis par le RAG pour répondre à la question (leur contenu et leur référence)
3. la réponse apportée
4. un commentaire vrai sur lequel tu doit t'appuyer pour baser ton jugement

Les extraits proviennent de deux textes : DSP2 = directive (UE) 2015/2366 ; RTS-SCA = règlement délégué (UE) 2018/389.
Seuls les extraits fournis et le commentaire font foi — ta propre connaissance de la DSP2 ne doit JAMAIS servir à valider une affirmation.

Voici la question originale posée : 

{QUESTION ORIGINALE}

Voici la liste des extraits (pour chacun : sa référence, sa ligne de citation officielle, son contenu) :
- [{REF}] ({CITATION}) : "{TEXTE}"
- [{REF}] ({CITATION}) : "{TEXTE}"

Voici la réponse apportée :

{REPONSE}

Voici le commentaire sur lequel t'appuyer pour ton jugement :

{NOTE}

Ton jugement doit remonter sur les trois critères suivant :

- faithfulness : Ce critère ne porte que sur deux familles d'affirmations de la réponse (uniquement la réponse, pas le commentaire) : les affirmations NORMATIVES (une règle, un chiffre, une obligation, un délai, une définition juridique) et les affirmations qui ATTRIBUENT un contenu à une source nommée (règlement, directive, article, annexe…). Chacune d'elles doit être soutenue par les extraits que la réponse cite à son appui ; une attribution n'est soutenue que si les extraits soutiennent à la fois le contenu et l'attribution — que la source nommée figure ou non dans les extraits. Les ajouts pratiques non normatifs (conseils, exemples d'usage, renvois vers des organismes ou des sites) ne font PAS échouer ce critère, tant qu'ils n'attribuent aucun contenu à une source nommée.
- correctness : La réponse est-elle correcte d'un point de vu métier ? Ce critère doit être évalué en t'aidant du "commentaire vrai" fourni.
- refusal : la réponse déclare explicitement que la documentation fournie ne permet pas de répondre à la question — qu'elle propose ou non des informations connexes par ailleurs.

Tu dois attribuer à chaque critère s'il est vrai ou faux, et l'accompagner d'une ligne seulement de justification, rédigée en français. De plus, pour le critère "faithfulness", uniquement dans le cas où tu lui as attribué false, tu dois fournir la liste des affirmations normatives ou attribuées non soutenues que tu as détectées — pas les ajouts pratiques tolérés.

Je te précise que dans le cas où une réponse est un refus de répondre qui n'est accompagné d'aucune affirmation, alors le critère faithfulness vaut true par définition.
------