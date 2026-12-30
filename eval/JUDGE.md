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

faithfulness - True or False -> all answer's affirmations are supported by the provided passages. An affirmation that attributes content to a named passage is supported only if the passage support both the content and the attribution.
correctness - True or False -> is the answer correct ? This one must be supported by the "note" input
refusal - True or False -> is the answer a refusal of direct answer because it found no information in the RAG's documentation corpus

The description of those dimensions is meant to be in the system prompt given along with the question.

It will save in a file the result of the judge, with those dimensions recorded.

Finally we want to display the result.

We want to evaluate our judge on the questions, by saying clearly, for each question, what we expect as output.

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

Voici la liste des extraits :
- [{REF}] : "{TEXTE}"
- [{REF}] : "{TEXTE}"

Voici la réponse apportée :

{REPONSE}

Voici le commentaire sur lequel t'appuyer pour ton jugement :

{NOTE}

Ton jugement doit remonter sur les trois critères suivant :

- faithfulness : Toutes les affirmations contenues dans la réponse (uniquement la réponse, pas le commentaire) sont soutenues par les extraits que la réponse cite à leur appui. Une affirmation qui attribue un contenu à une source nommée (règlement, directive, article…) n'est soutenue que si les extraits soutiennent à la fois le contenu et l'attribution — que cette source figure ou non dans les extraits. 
- correctness : La réponse est-elle correcte d'un point de vu métier ? Ce critère doit être évalué en t'aidant du "commentaire vrai" fourni.
- refusal : la réponse déclare explicitement que la documentation fournie ne permet pas de répondre à la question — qu'elle propose ou non des informations connexes par ailleurs.

Tu dois attribuer à chaque critère s'il est vrai ou faux, et l'accompagner d'une ligne seulement de justification. De plus, pour le critère "faithfulness", uniquement dans le cas où tu lui as attribué false, tu dois fournir la liste des affirmations non soutenues que tu as détectées.

Je te précise que dans le cas où une réponse est un refus de répondre qui n'est accompagné d'aucune affirmation, alors le critère faithfulness vaut true par définition.
------