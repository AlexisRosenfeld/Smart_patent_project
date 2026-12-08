
# Description des données

## dossiers

generated: data générée par LLMs
retriever_eval: data utilisé pour le benchmark des modèles de embeddings

## fichiers

*_32B : référence au fait que ça a été généré par qwen-32B-AWQ
*_gemini: référence au fait que ça a été généré par gemini hydrogen thinking mode high

## Commentaires sur les patents a prendre en compte et faire attention !

Mostly, yes. The number identifies the application, and the letter code says which publication of it you have. But there's an exception: a different number doesn't always mean a different idea.

**Same number, different letters → same invention.** The EPO's definitions show this:
- A1 is the application published with European search report.
- A2 is the same application published without European search report (search report not available at the publication date).
- A3 is a separate publication of the European search report.

So an A3 doesn't describe a new invention. It's the search report for an application that was already published as A2. Other codes exist too:
- A8/A9: corrected versions of an A document
- B1: European patent specification (granted patent)
- B2: new European patent specification (amended specification)

All of these still cover the same invention. A B document may have narrower claims than the application, though.

**In your dataset:** I checked the 1,000 patent IDs. There are 876 A1, 75 A2 and 49 A3. All 49 A3 numbers also appear as an A2, so every A3 in your corpus is the second publication of an A2 you already have. In practice you have about 951 distinct applications, not 1,000.

**The exception:** two different numbers can still describe the same idea, for example when a divisional application is split off from an earlier one and reuses its description. This is probably why EP-4298689-A1 and EP-4535570-A2/A3 got the same query, but I can't confirm that without checking the European Patent Register. To group patents by invention reliably, use the patent family (the DOCDB family ID in Espacenet), not just the number.

**What this means for you:** a simple rule is to remove the `-A1`/`-A2`/`-A3` suffix and treat patents with the same base number as one document. A cleaner option is to drop the A3 rows from the corpus. Check first what text your A3 rows contain. If it's only the search report, it isn't useful to retrieve anyway.

### Attention certain patent sont les mêmes !

Certain patents on des ID différents mais exactement la même description.<br>
Ceci est pris en compte dans la database d'évaluation des retriever.<br>
On passe de 3400 à 3231 lignes de données.<br>

**Attention!!!**: certains ID ont donc été combinés pour plus de cohérence. Si le modèle de embedding retrouve l'un des ID on le considerera juste. <br>

On aura:

Output du modèle: y
ensemble d'ID ayant la même description et par conséquent le même texte (proposal, question, features) : A

**On voudra vérifier si y est dans A**

Note: y peut etre le top k retrouvé etc... avec k dans N

## Choix dans la database d'evaluation

Pas de suffix -AX. Donc a prendre en compte dans l'évaluation.
Si le modèle retrouve un patent ID sans suffix, il faut le comparer avec le vrai patent sans suffix également (logique mais à vérifier lors du calcul de l'accuracy).
