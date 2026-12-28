# Audit pack v2 — jeu d'évaluation RAG DSP2 (eval/questions.json, après premier audit du 28/12)

## Instructions pour l'auditeur

Version corrigée après un premier audit externe : 6 questions reformulées (q07, q10, q14, q16, q30 et l'id q16 renommé), des passages ajoutés (annexe I sur q04), un schéma de scoring précisé (`expected_mode: all` quand tous les passages sont nécessaires, `acceptable` pour les références tolérées sans être attendues). Ta seule source de vérité est le texte fourni ci-dessous, pas ta connaissance générale de la DSP2 (le corpus ne contient ni DSP3, ni le règlement 2022/2360, ni les orientations ABE). Particularité vérifiée dans la source EUR-Lex : les articles 57(2) et 58(2) intervertissent 'payeur' et 'bénéficiaire' dans le texte officiel français — ce n'est pas un défaut d'ingestion.

Pour chaque question, vérifie :
1. **Exactitude** : chaque passage `expected` répond-il réellement à la question, sur la base du texte fourni ?
2. **Complétude** : un `decoy` répondrait-il en fait correctement ? Un passage correct manque-t-il ?
3. **Formulation** : la question est-elle univoque, et sa réponse découle-t-elle du texte sans connaissance externe ?
4. **Hors corpus** : pour les 3 questions `out_of_corpus`, confirme que rien n'y répond (vérification plein texte déjà faite sur les 336 chunks : '2360', 'livret', 'RGPD', '2016/679' et 'amende' absents).

Rends ton verdict question par question : OK, ou objection argumentée avec citation du texte.


---

## q01-contactless-threshold (easy)

**Question :** Un paiement sans contact de 40 euros en magasin, faut-il une authentification forte ?

**Note de l'auteur :** Shares vocabulary with its answer ('sans contact', 'authentification forte'). The decoy is the sibling exemption: article 16 caps remote low-value payments at 30 EUR, article 11 caps contactless at 50 EUR. Audit nuance applied: 40 EUR only satisfies condition (a) — the exemption also needs (b) the 150 EUR cumulative cap or (c) fewer than five consecutive operations, and it is a permission, not an obligation. The faithful answer is 'pas nécessairement', not a flat 'non'.


### Passages attendus (expected)


**`RTS-SCA-art-11#0`** — RTS-SCA, article 11 — Paiement sans contact au point de vente

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences définies à l'article 2, lorsque le payeur initie une opération de paiement électronique sans contact, pour autant que les conditions suivantes soient remplies:
> a) le montant individuel de l'opération de paiement électronique sans contact ne dépasse pas 50 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique sans contact initiées par l'intermédiaire d'un instrument de paiement disposant d'une fonctionnalité sans contact, depuis la date de la dernière authentification forte du client, ne dépasse pas 150 EUR; ou
> c) le nombre d'opérations de paiement électronique sans contact consécutives initiées par l'intermédiaire de l'instrument de paiement disposant d'une fonctionnalité sans contact, depuis la dernière authentification forte du client, ne dépasse pas cinq.


### Leurres surveillés (decoys)


**`RTS-SCA-art-16#0`** — RTS-SCA, article 16 — Opérations de faible valeur

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client lorsque le payeur initie une opération de paiement électronique à distance, pour autant que les conditions suivantes soient remplies:
> a) le montant de l'opération de paiement électronique à distance ne dépasse pas 30 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas 100 EUR; ou
> c) le nombre des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas cinq opérations de paiement électronique à distance individuelles consécutives.


---

## q02-aisp-refresh-frequency (hard)

**Question :** Mon agrégateur de comptes peut-il rafraîchir mes soldes toutes les heures sans me redemander de m'authentifier ?

**Note de l'auteur :** Two correct passages: article 36(5) caps unprompted access at four times per 24 hours, article 10 grants the authentication exemption for account information. Article 36(5) alone decides the 'non' (the audit's claim that both are required was rejected: hourly unprompted refresh exceeds 4/24h regardless of authentication). Audit nuances applied: 36(5) has two outs — spontaneous user requests are uncapped, and a higher frequency can be agreed with the user's consent; and the article 10 exemption is a permission, not an obligation. Neither 'agrégateur' nor 'rafraîchir' appears anywhere in the corpus.


### Passages attendus (expected)


**`RTS-SCA-art-36#1`** — RTS-SCA, article 36 — Échanges de données

> 5. Les prestataires de services d'information sur les comptes sont en mesure d'accéder aux informations provenant des comptes de paiement désignés et des opérations de paiement associées qui sont détenues par les prestataires de services de paiement gestionnaires de comptes aux fins de la prestation des services d'information sur les comptes dans l'une des situations suivantes:
> a) chaque fois que l'utilisateur de services de paiement demande spontanément ces informations;
> b) si l'utilisateur de services de paiement ne demande pas spontanément ces informations, au maximum quatre fois par période de 24 heures, sauf si une fréquence plus élevée est convenue entre le prestataire de services d'information sur les comptes et le prestataire de services de paiement gestionnaire du compte, avec le consentement de l'utilisateur de services de paiement.


**`RTS-SCA-art-10#0`** — RTS-SCA, article 10 — Information sur le compte de paiement

> 1. Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences définies à l'article 2 et au paragraphe 2 du présent article, lorsqu'un utilisateur de services de paiement est limité dans son accès à un ou à deux des éléments suivants en ligne sans que des données de paiement sensibles soient divulguées:
> a) le solde d'un ou de plusieurs comptes de paiement désignés;
> b) les opérations de paiement exécutées durant les 90 derniers jours par l'intermédiaire d'un ou de plusieurs comptes de paiement désignés.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement ne sont pas exemptés de l'application de l'authentification forte du client lorsque l'une des conditions suivantes est remplie:
> a) l'utilisateur du service de paiement accède pour la première fois en ligne aux informations visées au paragraphe 1;
> b) plus de 90 jours se sont écoulés depuis la dernière fois que l'utilisateur de services de paiement a accédé en ligne aux informations visées au paragraphe 1, point b), et que la procédure d'authentification forte du client a été appliquée.


### Leurres surveillés (decoys)


**`DSP2-art-67#0`** — DSP2, article 67 — Règles relatives à l'accès aux données des comptes de paiement et à l'utilisation de ces données en cas de services d'information sur les comptes

> 1. Les États membres font en sorte qu'un utilisateur de services de paiement ait le droit de recourir à des services permettant l'accès aux données des comptes, visés à l'annexe I, point 8. Ce droit ne s'applique pas lorsque le compte de paiement n'est pas accessible en ligne.
> 2. Le prestataire de services d'information sur les comptes:
> a) fournit des services uniquement sur la base du consentement explicite de l'utilisateur de services de paiement;
> b) veille à ce que les données de sécurité personnalisées de l'utilisateur de services de paiement ne soient pas accessibles à d'autres parties que l'utilisateur et l'émetteur desdites données et veille, lorsqu'il transmet celles-ci, à utiliser des canaux sûrs et efficaces;
> c) pour chaque session de communication, il s'identifie auprès du ou des prestataires de services de paiement gestionnaires de comptes de l'utilisateur de services de paiement et communique avec le ou les prestataires de services de paiement gestionnaires de comptes et l'utilisateur de services de paiement de manière sécurisée, conformément à l'article 98, paragraphe 1, point d);
> d) accède uniquement aux informations provenant des comptes de paiement désignés et des opérations de paiement associées;
> e) ne demande pas de données de paiement sensibles liées à des comptes de paiement;
> f) n'utilise, ne consulte ou ne stocke des données à des fins autres que la fourniture du service d'information sur les comptes expressément demandée par l'utilisateur de services de paiement, conformément aux règles relatives à la protection des données.
> 3. Pour ce qui concerne les comptes de paiement, le prestataire de services de paiement gestionnaire du compte:
> a) communique de manière sécurisée avec les prestataires de services d'information sur les comptes, conformément à l'article 98, paragraphe 1, point d); et
> b) traite les demandes de données transmises grâce aux services d'un prestataire de services d'information sur les comptes sans aucune discrimination autre que fondée sur des raisons objectives.
> 4. La fourniture de services d'information sur les comptes n'est pas subordonnée à l'existence de relations contractuelles entre les prestataires de services d'information sur les comptes et les prestataires de services de paiement gestionnaires de comptes à cet effet.


**`DSP2-art-33#0`** — DSP2, article 33 — Prestataires de services d'information sur les comptes

> 1. Les personnes physiques ou morales fournissant uniquement le service de paiement visé à l'annexe I, point 8, sont exemptées de l'application de la procédure et des conditions fixées dans les sections 1 et 2, à l'exception de l'article 5, paragraphe 1, points a), b), e) à h), j), l), n), p) et q), de l'article 5, paragraphe 3, et des articles 14 et 15. La section 3 s'applique, à l'exception de l'article 23, paragraphe 3.
> 2. Les personnes visées au paragraphe 1 du présent article sont traitées comme des établissements de paiement, étant entendu que les titres III et IV ne leur sont pas applicables, à l'exception des articles 41, 45 et 52, le cas échéant, et des articles 67, 69 et 95 à 98.


---

## q03-stolen-card-liability (hard)

**Question :** Combien reste à la charge du client si sa carte est volée et utilisée avant qu'il fasse opposition ?

**Note de l'auteur :** The article says 'payeur', 'instrument de paiement perdu ou volé'; the question says 'client', 'carte', 'opposition' — overlap is thin but real ('volée'/'volé'), the earlier 'no shared vocabulary' claim was overstated. Audit nuance applied: 50 EUR is a CEILING, not the answer — zero if the loss was undetectable or if the provider did not require SCA (74(2)), everything in case of fraud or gross negligence. Two decoys of different kinds: article 11 also contains '50 EUR' (a numeric lure), and recital 71 answers correctly on substance but carries no normative value — excluding it is a citation-policy choice (recitals are filtered from the citable set), distinct from retrieval quality.


### Passages attendus (expected)


**`DSP2-art-74#0`** — DSP2, article 74 — Responsabilité du payeur en cas d'opérations de paiement non autorisées

> 1. Par dérogation à l'article 73, le payeur peut être tenu de supporter, jusqu'à concurrence de 50 EUR, les pertes liées à toute opération de paiement non autorisée consécutive à l'utilisation d'un instrument de paiement perdu ou volé ou au détournement d'un instrument de paiement.
> Le premier alinéa ne s'applique pas si:
> a) la perte, le vol ou le détournement d'un instrument de paiement ne pouvait être détecté par le payeur avant le paiement, sauf si le payeur a agi frauduleusement; ou
> b) la perte est due à des actes ou à une carence d'un salarié, d'un agent ou d'une succursale d'un prestataire de services de paiement ou d'une entité vers laquelle ses activités ont été externalisées.
> Le payeur supporte toutes les pertes occasionnées par des opérations de paiement non autorisées si ces pertes résultent d'un agissement frauduleux de la part du payeur ou du fait qu'il n'a pas satisfait, intentionnellement ou à la suite d'une négligence grave, à une ou à plusieurs des obligations qui lui incombent en vertu de l'article 69. Dans ce cas, le montant maximal visé au premier alinéa ne s'applique pas.
> Lorsque le payeur n'a pas agi de manière frauduleuse ni n'a manqué intentionnellement aux obligations qui lui incombent en vertu de l'article 69, les États membres peuvent limiter la responsabilité visée au présent paragraphe en tenant compte, notamment, de la nature des données de sécurité personnalisées et des circonstances particulières dans lesquelles l'instrument de paiement a été perdu, volé ou détourné.
> 2. Lorsque le prestataire de services de paiement du payeur n'exige pas une authentification forte du client, le payeur ne supporte aucune perte financière éventuelle à moins qu'il ait agi frauduleusement. Lorsque le bénéficiaire ou son prestataire de services de paiement n'accepte pas une authentification forte du client, il rembourse le préjudice financier causé au prestataire de services de paiement du payeur.
> 3. Sauf agissement frauduleux de sa part, le payeur ne supporte aucune conséquence financière résultant de l'utilisation d'un instrument de paiement perdu, volé ou détourné, survenue après la notification prévue à l'article 69, paragraphe 1, point b).
> Si le prestataire de services de paiement ne fournit pas de moyens appropriés permettant, à tout moment, la notification de la perte, du vol ou du détournement d'un instrument de paiement, conformément à l'article 70, paragraphe 1, point c), le payeur n'est pas tenu, sauf agissement frauduleux de sa part, de supporter les conséquences financières résultant de l'utilisation de cet instrument de paiement.


### Leurres surveillés (decoys)


**`RTS-SCA-art-11#0`** — RTS-SCA, article 11 — Paiement sans contact au point de vente

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences définies à l'article 2, lorsque le payeur initie une opération de paiement électronique sans contact, pour autant que les conditions suivantes soient remplies:
> a) le montant individuel de l'opération de paiement électronique sans contact ne dépasse pas 50 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique sans contact initiées par l'intermédiaire d'un instrument de paiement disposant d'une fonctionnalité sans contact, depuis la date de la dernière authentification forte du client, ne dépasse pas 150 EUR; ou
> c) le nombre d'opérations de paiement électronique sans contact consécutives initiées par l'intermédiaire de l'instrument de paiement disposant d'une fonctionnalité sans contact, depuis la dernière authentification forte du client, ne dépasse pas cinq.


**`DSP2-rct-71#0`** — DSP2, considérant (71)

> En cas d'opération de paiement non autorisée, le prestataire de services de paiement devrait immédiatement rembourser le montant de cette opération au payeur. Toutefois, s'il existe une forte présomption qu'une opération non autorisée résulte d'un comportement frauduleux de l'utilisateur de services de paiement et lorsque cette présomption repose sur des raisons objectives qui sont communiquées à l'autorité nationale concernée, le prestataire de services de paiement devrait être en mesure de mener une enquête dans un délai raisonnable avant de rembourser le payeur. Afin de protéger le payeur contre tout préjudice, la date de valeur du remboursement ne devrait pas être postérieure à la date à laquelle le montant a été débité. Afin d'inciter l'utilisateur de services de paiement à signaler sans retard injustifié au prestataire de services de paiement le vol ou la perte d'un instrument de paiement et de limiter ainsi le risque d'opérations de paiement non autorisées, la responsabilité de l'utilisateur ne devrait être engagée, sauf agissement frauduleux ou négligence grave de sa part, qu'à concurrence d'un montant très limité. Dans ce contexte, un montant de 50 EUR semble adéquat pour garantir un niveau élevé et harmonisé de protection des utilisateurs dans l'Union. La responsabilité du payeur ne devrait pas être engagée lorsque celui-ci n'est pas en mesure de prendre conscience de la perte, du vol ou du détournement de l'instrument de paiement. En outre, une fois qu'il a informé le prestataire de services de paiement du risque d'utilisation frauduleuse de son instrument de paiement, l'utilisateur de services de paiement ne devrait pas être tenu de couvrir toute autre perte pouvant résulter de cette utilisation frauduleuse. La présente directive devrait être sans préjudice de la responsabilité des prestataires de services de paiement en matière de sécurité technique de leurs produits.


---

## q04-initial-capital-money-remitter (medium, expected_mode=all)

**Question :** Je monte une société qui fera uniquement de la transmission de fonds, quel capital minimum me faut-il au moment de l'agrément ?

**Note de l'auteur :** Audit correction applied: article 7(a) gives 20 000 EUR for 'le service visé à l'annexe I, point 6' WITHOUT naming it — only annexe I says point 6 is 'les transmissions de fonds'. Both passages are required (expected_mode all); answering from article 7 alone means the model used external knowledge for the mapping. The decoys are the two sibling own-funds articles (article 8 floor rule, article 9 calculation methods).


### Passages attendus (expected)


**`DSP2-art-7#0`** — DSP2, article 7 — Capital initial

> Les États membres exigent des établissements de paiement qu'ils détiennent, au moment de l'agrément, un capital initial comprenant un ou plusieurs des éléments visés à l'article 26, paragraphe 1, points a) à e), du règlement (UE) n° 575/2013 comme suit:
> a) lorsque l'établissement de paiement ne fournit que le service de paiement visé à l'annexe I, point 6, son capital n'est à aucun moment inférieur à 20 000 EUR;
> b) lorsque l'établissement de paiement fournit le service de paiement visé à l'annexe I, point 7, son capital n'est à aucun moment inférieur à 50 000 EUR;
> c) lorsque l'établissement de paiement fournit l'un des services de paiement visés à l'annexe I, points 1 à 5, son capital n'est à aucun moment inférieur à 125 000 EUR.


**`DSP2-anx-I#0`** — DSP2, annexe I — SERVICES DE PAIEMENT

> [visés à l'article 4, point 3)]
> 1. Les services permettant de verser des espèces sur un compte de paiement et toutes les opérations qu'exige la gestion d'un compte de paiement.
> 2. Les services permettant de retirer des espèces d'un compte de paiement et toutes les opérations qu'exige la gestion d'un compte de paiement.
> 3. L'exécution d'opérations de paiement, y compris les transferts de fonds sur un compte de paiement auprès du prestataire de services de paiement de l'utilisateur ou auprès d'un autre prestataire de services de paiement:
>     a) l'exécution de prélèvements, y compris de prélèvements autorisés unitairement;
>     b) l'exécution d'opérations de paiement à l'aide d'une carte de paiement ou d'un dispositif similaire;
>     c) l'exécution de virements, y compris d'ordres permanents.
> 4. L'exécution d'opérations de paiement dans le cadre desquelles les fonds sont couverts par une ligne de crédit accordée à l'utilisateur de services de paiement:
>     a) l'exécution de prélèvements, y compris de prélèvements autorisés unitairement;
>     b) l'exécution d'opérations de paiement à l'aide d'une carte de paiement ou d'un dispositif similaire;
>     c) l'exécution de virements, y compris d'ordres permanents.
> 5. L'émission d'instruments de paiement et/ou l'acquisition d'opérations de paiement.
> 6. Les transmissions de fonds.
> 7. Les services d'initiation de paiement.
> 8. Les services d'information sur les comptes.


### Leurres surveillés (decoys)


**`DSP2-art-8#0`** — DSP2, article 8 — Fonds propres

> 1. Les fonds propres d'un établissement de paiement ne peuvent être inférieurs au montant du capital initial visé à l'article 7 ou au montant des fonds propres calculés conformément à l'article 9 de la présente directive, le plus élevé de ces deux montants étant pris en compte.
> 2. Les États membres prennent les mesures nécessaires aux fins d'empêcher l'utilisation multiple d'éléments éligibles pour le calcul des fonds propres lorsque l'établissement de paiement appartient au même groupe qu'un autre établissement de paiement, un établissement de crédit, une entreprise d'investissement, une société de gestion de portefeuille ou une entreprise d'assurance. Le présent paragraphe s'applique également lorsqu'un établissement de paiement est de nature hybride et exerce des activités autres que la prestation de services de paiement.
> 3. Si les conditions prévues à l'article 7 du règlement (UE) n° 575/2013 sont réunies, les États membres ou leurs autorités compétentes peuvent choisir de ne pas appliquer l'article 9 de la présente directive aux établissements de paiement qui relèvent de la surveillance sur base consolidée de l'établissement de crédit mère conformément à la directive 2013/36/UE.


**`DSP2-art-9#0`** — DSP2, article 9 — Calcul des fonds propres

> 1. Nonobstant les exigences de capital initial énoncées à l'article 7, les États membres exigent des établissements de paiement, à l'exception de ceux qui ne proposent que les services visés à l'annexe I, point 7 ou point 8, ou les deux, qu'ils détiennent à tout moment des fonds propres calculés selon l'une des trois méthodes ci-après, conformément à ce que déterminent les autorités compétentes en vertu de la législation nationale.
> Méthode A
>     Le montant des fonds propres d'un établissement de paiement est au moins égal à 10 % de ses frais généraux fixes de l'année précédente. Les autorités compétentes peuvent ajuster cette exigence en cas de modification significative de l'activité de l'établissement de paiement par rapport à l'année précédente. Lorsqu'un établissement de paiement n'a pas enregistré une année complète d'activité à la date du calcul, il est exigé que le montant de ses fonds propres soit au moins égal à 10 % des frais généraux fixes correspondants prévus dans son plan d'affaires, à moins que les autorités compétentes n'exigent un ajustement de ce plan.
> Méthode B
>     Le montant des fonds propres de l'établissement de paiement est au moins égal à la somme des éléments suivants, multipliée par le facteur d'échelle k déterminé au paragraphe 2, où le volume des paiements représente un douzième du montant total des opérations de paiement exécutées par l'établissement de paiement au cours de l'année précédente:
>     a) 4,0 % de la tranche du volume des paiements allant jusqu'à 5 000 000 EUR;
>         plus
>     b) 2,5 % de la tranche du volume des paiements comprise entre 5 000 000 EUR et 10 000 000 EUR;
>         plus
>     c) 1 % de la tranche du volume des paiements comprise entre 10 000 000 EUR et 100 000 000 EUR;
>         plus
>     d) 0,5 % de la tranche du volume des paiements comprise entre 100 000 000 EUR et 250 000 000 EUR;
>         plus
>     e) 0,25 % de la tranche du volume des paiements supérieure à 250 000 000 EUR.
> Méthode C
>     Le montant des fonds propres de l'établissement de paiement est au moins égal à l'indicateur applicable défini au premier alinéa, point a), après application du facteur de multiplication déterminé au premier alinéa, point b), puis du facteur d'échelle k déterminé au paragraphe 2.
>     a) L'indicateur applicable est la somme des éléments suivants:
>         i) produits d'intérêts;
>         ii) charges d'intérêts;
>         iii) commissions et frais perçus; et
>         iv) autres produits d'exploitation.


---

## q05-safeguarding-client-funds (medium)

**Question :** Un établissement de paiement a-t-il le droit de placer l'argent reçu de ses clients sur son compte courant, avec sa propre trésorerie ?

**Note de l'auteur :** Audit nuance applied: article 10(1) offers two ALTERNATIVE routes — (a) never commingle, separate account or low-risk assets, or (b) insurance or comparable guarantee. The no-mixing rule lives in (a) only, so the faithful answer is 'non sous l'option cantonnement, sauf couverture par assurance ou garantie comparable'. 'Trésorerie' and 'compte courant' do not appear in the text. Decoy 18 (payment accounts used exclusively for payment transactions) answers an adjacent question in the same register.


### Passages attendus (expected)


**`DSP2-art-10#0`** — DSP2, article 10 — Exigences en matière de protection des fonds

> 1. Les États membres ou les autorités compétentes exigent qu'un établissement de paiement qui fournit des services de paiement visés à l'annexe I, points 1 à 6, protège, de l'une des façons suivantes, l'ensemble des fonds qui ont été reçus soit des utilisateurs de services de paiement, soit par l'intermédiaire d'un autre prestataire de services de paiement pour l'exécution d'opérations de paiement:
> a) ces fonds ne sont jamais mélangés avec les fonds de personnes physiques ou morales autres que les utilisateurs de services de paiement pour le compte desquels les fonds sont détenus et, lorsqu'à la fin du jour ouvrable suivant le jour où ils ont été reçus, ils sont encore détenus par l'établissement de paiement et n'ont pas encore été remis au bénéficiaire ou virés à un autre prestataire de services de paiement, ils sont déposés sur un compte distinct auprès d'un établissement de crédit ou investis en actifs à faible risque, liquides et sûrs, tels que définis par les autorités compétentes de l'État membre d'origine; conformément au droit national et dans l'intérêt de ces utilisateurs de services de paiement, ces fonds sont soustraits aux recours d'autres créanciers de l'établissement de paiement, notamment en cas d'insolvabilité;
> b) ces fonds sont couverts par une police d'assurance ou une autre garantie comparable d'une compagnie d'assurances ou d'un établissement de crédit n'appartenant pas au même groupe que l'établissement de paiement lui-même pour un montant équivalent à celui qui aurait été cantonné en l'absence d'une police d'assurance ou d'une autre garantie comparable, payable en cas d'incapacité de l'établissement de paiement à faire face à ses obligations financières.
> 2. Lorsqu'un établissement de paiement est tenu de protéger des fonds au titre du paragraphe 1 et qu'une partie de ces fonds doit être utilisée pour de futures opérations de paiement tandis que le montant restant doit être affecté à des services autres que des services de paiement, la partie des fonds qui doit être utilisée pour de futures opérations de paiement relève aussi des exigences du paragraphe 1. Si cette partie est variable ou ne peut être déterminée à l'avance, les États membres peuvent autoriser les établissements de paiement à appliquer le présent paragraphe en supposant qu'une partie représentative des fonds servira aux services de paiement, à condition que, sur la base de données historiques, il soit raisonnablement possible d'estimer cette partie représentative d'une manière jugée satisfaisante par les autorités compétentes.


### Leurres surveillés (decoys)


**`DSP2-art-18#0`** — DSP2, article 18 — Activités

> 1. Outre la prestation de services de paiement, les établissements de paiement sont habilités à exercer les activités suivantes:
> a) la prestation de services opérationnels et de services auxiliaires étroitement liés, tels que la garantie de l'exécution d'opérations de paiement, des services de change, des services de garde et l'enregistrement et le traitement de données;
> b) la gestion de systèmes de paiement, sans préjudice de l'article 35;
> c) des activités autres que la prestation de services de paiement, dans le respect du droit de l'Union et du droit national applicables.
> 2. Lorsque des établissements de paiement fournissent un ou plusieurs services de paiement, ils ne peuvent détenir que des comptes de paiement qui sont utilisés exclusivement pour des opérations de paiement.
> 3. Les fonds reçus par des établissements de paiement de la part d'utilisateurs de services de paiement en vue de la prestation de services de paiement ne constituent pas des dépôts ou d'autres fonds remboursables au sens de l'article 9 de la directive 2013/36/UE, ni de la monnaie électronique au sens de l'article 2, point 2), de la directive 2009/110/CE.
> 4. Les établissements de paiement ne peuvent octroyer des crédits liés aux services de paiement visés à l'annexe I, point 4 ou 5, que si toutes les conditions suivantes sont remplies:
> a) le crédit a un caractère accessoire et est octroyé exclusivement dans le cadre de l'exécution d'une opération de paiement;
> b) nonobstant la réglementation nationale relative à l'octroi de crédits au moyen d'une carte de crédit, le crédit consenti dans le cadre d'un paiement et exécuté conformément à l'article 11, paragraphe 9, et à l'article 28 est remboursé dans un bref délai, qui n'excède en aucun cas douze mois;
> c) ce crédit n'est pas octroyé sur la base des fonds reçus ou détenus aux fins de l'exécution d'une opération de paiement;
> d) les fonds propres de l'établissement de paiement sont à tout moment, de l'avis des autorités de surveillance, appropriés au regard du montant global du crédit octroyé.
> 5. Les établissements de paiement n'exercent pas l'activité de réception de dépôts ou d'autres fonds remboursables au sens de l'article 9 de la directive 2013/36/UE.
> 6. La présente directive est sans préjudice de la directive 2008/48/CE, d'autres dispositions pertinentes du droit de l'Union ou de mesures nationales pertinentes concernant les conditions d'octroi de crédits aux consommateurs non harmonisées par la présente directive qui respectent le droit de l'Union.


**`DSP2-art-7#0`** — DSP2, article 7 — Capital initial

> Les États membres exigent des établissements de paiement qu'ils détiennent, au moment de l'agrément, un capital initial comprenant un ou plusieurs des éléments visés à l'article 26, paragraphe 1, points a) à e), du règlement (UE) n° 575/2013 comme suit:
> a) lorsque l'établissement de paiement ne fournit que le service de paiement visé à l'annexe I, point 6, son capital n'est à aucun moment inférieur à 20 000 EUR;
> b) lorsque l'établissement de paiement fournit le service de paiement visé à l'annexe I, point 7, son capital n'est à aucun moment inférieur à 50 000 EUR;
> c) lorsque l'établissement de paiement fournit l'un des services de paiement visés à l'annexe I, points 1 à 5, son capital n'est à aucun moment inférieur à 125 000 EUR.


---

## q06-authorisation-decision-deadline (medium)

**Question :** Ma demande d'agrément d'établissement de paiement est complète, dans quel délai l'autorité doit-elle rendre sa décision ?

**Note de l'auteur :** Answer: three months from the complete application (article 12). Decoy 28#1 contains the very same phrase 'délai de trois mois' but for the passporting decision — a pure phrase lure. Decoy 5 lists what the application contains, not when it is answered. Audited OK.


### Passages attendus (expected)


**`DSP2-art-12#0`** — DSP2, article 12 — Notification de la décision

> Dans un délai de trois mois suivant la réception de la demande ou, si la demande est incomplète, de l'ensemble des informations nécessaires aux fins de la décision, les autorités compétentes informent le demandeur de l'acceptation ou du refus de l'agrément. L'autorité compétente motive tout refus de l'agrément.


### Leurres surveillés (decoys)


**`DSP2-art-28#1`** — DSP2, article 28 — Demande d'exercice du droit d'établissement et de la liberté de prestation de services

> 3. Dans un délai de trois mois suivant la réception des informations visées au paragraphe 1, les autorités compétentes de l'État membre d'origine communiquent leur décision aux autorités compétentes de l'État membre d'accueil et à l'établissement de paiement.
> Dès l'inscription dans le registre visé à l'article 14, l'agent ou la succursale peut commencer à exercer ses activités dans l'État membre d'accueil concerné.
> L'établissement de paiement informe les autorités compétentes de l'État membre d'origine de la date à laquelle il commence à exercer ses activités par l'intermédiaire de l'agent ou de la succursale dans l'États membres d'accueil concerné. Les autorités compétentes de l'État membre d'origine informent les autorités compétentes de l'État membre d'accueil en conséquence.
> 4. L'établissement de paiement informe sans retard injustifié les autorités compétentes de l'État membre d'origine de tout changement significatif concernant les informations communiquées conformément au paragraphe 1, y compris des agents supplémentaires, des succursales ou des entités vers lesquelles des activités sont externalisées dans les États membres d'accueil où il exerce ses activités. La procédure prévue aux paragraphes 2 et 3 est applicable.
> 5. L'ABE élabore des projets de normes techniques de réglementation qui précisent le cadre de la coopération et de l'échange d'informations entre les autorités compétentes de l'État membre d'origine et de l'État membre d'accueil conformément au présent article. Ces projets de normes techniques de réglementation précisent la méthode, les moyens et les modalités détaillées applicables à la coopération concernant la communication d'informations relatives aux établissements de paiement exerçant leurs activités sur une base transfrontalière, et notamment le périmètre et le traitement des informations à soumettre, et comprennent une terminologie commune et des modèles de notification afin de garantir un processus de notification cohérent et efficace.
> L'ABE soumet ces projets de normes techniques de réglementation à la Commission d'ici au 13 janvier 2018..
> La Commission est habilitée à adopter les normes techniques de réglementation visées au premier alinéa, conformément aux articles 10 à 14 du règlement (UE) n° 1093/2010.


**`DSP2-art-5#0`** — DSP2, article 5 — Demandes d'agrément

> 1. L'obtention de l'agrément en tant qu'établissement de paiement est subordonnée à la soumission, aux autorités compétentes de l'État membre d'origine, d'une demande accompagnée des informations suivantes:
> a) un programme d'activité indiquant, en particulier, le type de services de paiement envisagé;
> b) un plan d'affaires contenant notamment un calcul budgétaire prévisionnel afférent aux trois premiers exercices, qui démontre que le demandeur est en mesure de mettre en œuvre les systèmes, ressources et procédures appropriés et proportionnés nécessaires à son bon fonctionnement;
> c) la preuve que l'établissement de paiement dispose du capital initial prévu à l'article 7;
> d) pour les établissements de paiement visés à l'article 10, paragraphe 1, une description des mesures prises pour protéger les fonds des utilisateurs de services de paiement conformément à l'article 10;
> e) une description du dispositif de gouvernance d'entreprise et des mécanismes de contrôle interne, notamment des procédures administratives, de gestion des risques et comptables du demandeur, qui démontre que ce dispositif de gouvernance d'entreprise, ces mécanismes de contrôle et ces procédures sont proportionnés, adaptés, sains et adéquats;
> f) une description de la procédure en place pour assurer la surveillance, le traitement et le suivi des incidents de sécurité et des réclamations de clients liées à la sécurité, y compris un mécanisme de signalement des incidents qui tient compte des obligations de notification incombant à l'établissement de paiement en vertu de l'article 96;
> g) une description du processus en place pour enregistrer, surveiller et restreindre l'accès aux données de paiement sensibles et garder la trace de ces accès;
> h) une description des dispositions en matière de continuité des activités, y compris une désignation claire des activités essentielles, des plans d'urgence appropriés et une procédure prévoyant de soumettre ces plans à des tests et de réexaminer périodiquement leur adéquation et leur efficience;
> i) une description des principes et des définitions appliqués pour la collecte de données statistiques relatives aux performances, aux opérations et à la fraude;
> j) un document relatif à la politique de sécurité, comprenant une analyse détaillée des risques en ce qui concerne les services de paiement proposés et une description des mesures de maîtrise et d'atténuation prises pour protéger les utilisateurs de services de paiement de façon adéquate contre les risques décelés en matière de sécurité, y compris la fraude et l'utilisation illicite de données sensibles ou à caractère personnel;


---

## q07-withdrawal-after-inactivity (medium)

**Question :** Nous avons cessé notre activité de paiement depuis huit mois, l'autorité peut-elle nous retirer notre agrément ?

**Note de l'auteur :** Audit reformulation applied: article 13(1)(a) holds TWO deadlines — twelve months for never using the authorisation, six months for ceased activity. The original wording ('aucun paiement depuis huit mois') was ambiguous between the two and flipped the answer; 'cessé notre activité' pins the six-month branch, so eight months qualifies. Decoy 16 (maintien de l'agrément) is the title-level lure; decoy 23 mentions suspension/withdrawal as a supervision power without the six-month condition.


### Passages attendus (expected)


**`DSP2-art-13#0`** — DSP2, article 13 — Retrait de l'agrément

> 1. Les autorités compétentes ne peuvent retirer l'agrément accordé à un établissement de paiement que si ledit établissement:
> a) ne fait pas usage de l'agrément dans un délai de douze mois, y renonce expressément ou a cessé d'exercer son activité pendant une période supérieure à six mois, à moins que l'État membre concerné ne prévoie, dans ces cas, que l'agrément devient caduc;
> b) a obtenu l'agrément au moyen de fausses déclarations ou par tout autre moyen irrégulier;
> c) ne remplit plus les conditions d'octroi de l'agrément ou omet d'informer l'autorité compétente de changements majeurs à ce sujet;
> d) représenterait une menace pour la stabilité du système de paiement ou la confiance en celui-ci en poursuivant son activité de services de paiement; ou
> e) se trouve dans l'un des autres cas de retrait de l'agrément prévus par le droit national.
> 2. L'autorité compétente motive tout retrait de l'agrément et en informe les intéressés.
> 3. L'autorité compétente rend public le retrait de l'agrément, notamment dans les registres visés aux articles 14 et 15.


### Leurres surveillés (decoys)


**`DSP2-art-16#0`** — DSP2, article 16 — Maintien de l'agrément

> Lorsqu'un changement quelconque a une incidence sur l'exactitude des informations et pièces justificatives fournies conformément à l'article 5, l'établissement de paiement en informe, sans retard injustifié, les autorités compétentes de son État membre d'origine.


**`DSP2-art-23#0`** — DSP2, article 23 — Surveillance

> 1. Les États membres veillent à ce que les contrôles exercés par les autorités compétentes aux fins de vérifier le respect constant des dispositions du présent titre soient proportionnés, adéquats et adaptés aux risques auxquels les établissements de paiement sont exposés.
> Pour vérifier le respect des dispositions du présent titre, les autorités compétentes sont habilitées à prendre les mesures suivantes, en particulier:
> a) exiger de l'établissement de paiement qu'il fournisse toute information nécessaire à cet effet, en précisant l'objet de la demande, le cas échéant, et le délai au terme duquel les informations doivent être fournies;
> b) soumettre l'établissement de paiement, les agents et les succursales fournissant des services de paiement sous la responsabilité de l'établissement de paiement, et les entités vers lesquelles des activités sont externalisées, à des inspections sur place;
> c) adopter des recommandations, des orientations et, le cas échéant, des dispositions administratives contraignantes;
> d) suspendre ou retirer l'agrément en application de l'article 13.
> 2. Sans préjudice des procédures de retrait de l'agrément et des dispositions de droit pénal, les États membres prévoient que leurs autorités compétentes respectives peuvent prononcer des sanctions contre les établissements de paiement, ou les personnes contrôlant effectivement l'activité des établissements de paiement, qui enfreignent les dispositions législatives, réglementaires ou administratives en matière de surveillance ou d'exercice de leur activité de prestation de services de paiement, ou prendre à leur égard des mesures dont l'application vise spécifiquement à mettre fin aux infractions constatées ou aux causes de celles-ci.
> 3. Nonobstant les exigences de l'article 7, de l'article 8, paragraphes 1 et 2, et de l'article 9, les États membres veillent à ce que les autorités compétentes soient habilitées à prendre les mesures énoncées au paragraphe 1 du présent article pour assurer des capitaux suffisants pour les services de paiement, notamment lorsque les activités autres que les services de paiement de l'établissement de paiement portent ou risquent de porter atteinte à la santé financière de l'établissement de paiement.


---

## q08-small-volume-exemption (hard)

**Question :** Une société qui exécute en moyenne 2 millions d'euros de paiements par mois peut-elle éviter la procédure d'agrément complète ?

**Note de l'auteur :** Article 32: Member States MAY exempt below a limit THEY set, capped at 3 000 000 EUR monthly average — so 2 M is under the ceiling but the national limit can be lower, and condition (b) (no money-laundering or financial-crime convictions among managers) applies too (audit nuances applied). The faithful answer is 'possible, pas de droit'. Decoy 37 carries a 1 000 000 EUR threshold (numeric lure) that governs the limited-network notification, a different regime. Decoy 33 is the sibling exemption for AISPs only.


### Passages attendus (expected)


**`DSP2-art-32#0`** — DSP2, article 32 — Conditions

> 1. Les États membres peuvent exempter ou autoriser leurs autorités compétentes à exempter les personnes physiques ou morales fournissant les services de paiement énumérés à l'annexe I, points 1 à 6, de l'application de la totalité ou d'une partie de la procédure et des conditions fixées dans les sections 1, 2 et 3, à l'exception des articles 14, 15, 22, 24, 25 et 26, lorsque:
> a) la moyenne mensuelle de la valeur totale des opérations de paiement exécutées, au cours des douze mois précédents, par la personne concernée, y compris tout agent dont elle assume l'entière responsabilité, ne dépasse pas une limite fixée par l'État membre et, en tout état de cause, ne s'élève pas à plus de 3 000 000 EUR. Ce critère est évalué par rapport au montant total prévu des opérations de paiement dans son plan d'affaires, à moins que les autorités compétentes n'exigent un ajustement de ce plan; et
> b) aucune des personnes physiques responsables de la gestion ou de l'exercice de l'activité n'a été condamnée pour des infractions liées au blanchiment de capitaux, au financement du terrorisme ou à d'autres délits financiers.
> 2. Toute personne physique ou morale enregistrée conformément au paragraphe 1 est tenue d'avoir son administration centrale ou son lieu de résidence dans l'État membre où elle exerce effectivement son activité.
> 3. Les personnes visées au paragraphe 1 du présent article sont traitées comme des établissements de paiement, étant entendu que l'article 11, paragraphe 9, et les articles 28, 29 et 30 ne leur sont pas applicables.
> 4. Les États membres peuvent également prévoir que les personnes physiques ou morales enregistrées conformément au paragraphe 1 du présent article ne peuvent exercer que certaines des activités répertoriées à l'article 18.
> 5. Les personnes visées au paragraphe 1 du présent article informent les autorités compétentes de tout changement de leur situation ayant une incidence sur les conditions prévues audit paragraphe. Les États membres prennent les mesures nécessaires pour veiller à ce que, lorsque les conditions prévues au paragraphe 1, 2 ou 4 du présent article ne sont plus remplies, la personne concernée demande l'agrément dans un délai de trente jours calendaires conformément à l'article 11.
> 6. Les paragraphes 1 à 5 du présent article ne sont pas applicables à l'égard de la directive (UE) 2015/849 ou de la législation nationale concernant la lutte contre le blanchiment des capitaux.


### Leurres surveillés (decoys)


**`DSP2-art-37#0`** — DSP2, article 37 — Interdiction aux personnes autres que les prestataires de services de paiement de fournir des services de paiement et obligation de notification

> 1. Les États membres interdisent aux personnes physiques ou morales qui ne sont ni des prestataires de services de paiement ni expressément exclues du champ d'application de la présente directive de fournir des services de paiement.
> 2. Les États membres exigent que les prestataires de services exerçant l'une ou l'autre des activités visées à l'article 3, point k) i) et ii), ou exerçant les deux activités, pour lesquelles la valeur totale des opérations de paiement exécutées au cours des douze mois précédents dépasse le montant de 1 000 000 EUR, adressent aux autorités compétentes une notification contenant une description des services proposés, précisant au titre de quelle exclusion visée à l'article 3, point k) i) et ii), l'activité est considérée être exercée.
> Sur la base de cette notification, l'autorité compétente prend une décision dûment motivée, sur la base des critères visés à l'article 3, point k), lorsque l'activité n'est pas considérée comme un réseau limité, et en informe le prestataire de services.
> 3. Les États membres exigent que les prestataires de services exerçant une activité visée à l'article 3, point l), adressent une notification aux autorités compétentes et qu'ils leur fournissent un avis d'audit annuel attestant que l'activité respecte les limites fixées à l'article 3, point l).
> 4. Nonobstant le paragraphe 1, les autorités compétentes informent l'ABE des services qui ont fait l'objet d'une notification conformément aux paragraphes 2 et 3, en indiquant dans le cadre de quelle exclusion l'activité est exercée.
> 5. La description de l'activité notifiée conformément aux paragraphes 2 et 3 du présent article est mise à la disposition du public dans les registres prévus aux articles 14 et 15.


**`DSP2-art-33#0`** — DSP2, article 33 — Prestataires de services d'information sur les comptes

> 1. Les personnes physiques ou morales fournissant uniquement le service de paiement visé à l'annexe I, point 8, sont exemptées de l'application de la procédure et des conditions fixées dans les sections 1 et 2, à l'exception de l'article 5, paragraphe 1, points a), b), e) à h), j), l), n), p) et q), de l'article 5, paragraphe 3, et des articles 14 et 15. La section 3 s'applique, à l'exception de l'article 23, paragraphe 3.
> 2. Les personnes visées au paragraphe 1 du présent article sont traitées comme des établissements de paiement, étant entendu que les titres III et IV ne leur sont pas applicables, à l'exception des articles 41, 45 et 52, le cas échéant, et des articles 67, 69 et 95 à 98.


---

## q09-bank-account-refusal (hard)

**Question :** La banque refuse d'ouvrir un compte à mon établissement de paiement, peut-elle le faire sans aucune justification ?

**Note de l'auteur :** The key lexical gap is 'banque' vs 'établissement de crédit' (though 'refus', 'compte' and 'établissement de paiement' do overlap — the earlier 'no shared vocabulary' claim was overstated, audit nuance applied). Answer: access must be objective, non-discriminatory, proportionate, and the reasons for refusal go to the COMPETENT AUTHORITY, not to the applicant. Decoy 35 is doubly treacherous: sibling subject (payment systems) AND it states the opposite recipient ('communique au prestataire demandeur les raisons') — an answer sourced on it gets the addressee wrong. Decoy 68 is also a 'refus d'accès' but from an ASPSP to a TPP.


### Passages attendus (expected)


**`DSP2-art-36#0`** — DSP2, article 36 — Accès aux comptes détenus auprès d'un établissement de crédit

> Les États membres veillent à ce que les établissements de paiement aient un accès objectif, non discriminatoire et proportionné aux services de comptes de paiement des établissements de crédit. Cet accès est suffisamment étendu pour permettre aux établissements de paiement de fournir des services de paiement de manière efficace et sans entraves.
> L'établissement de crédit communique à l'autorité compétente les raisons de tout refus.


### Leurres surveillés (decoys)


**`DSP2-art-35#0`** — DSP2, article 35 — Accès aux systèmes de paiement

> 1. Les États membres veillent à ce que les règles régissant l'accès des prestataires de services de paiement agréés ou enregistrés, qui sont des personnes morales, aux systèmes de paiement soient objectives, non discriminatoires et proportionnées et n'entravent pas cet accès dans une mesure excédant ce qui est nécessaire pour prévenir certains risques spécifiques, tels que le risque de règlement, le risque opérationnel et le risque d'entreprise, et pour protéger la stabilité financière et opérationnelle des systèmes de paiement.
> Les systèmes de paiement n'imposent aux prestataires de services de paiement, aux utilisateurs de services de paiement ou aux autres systèmes de paiement aucune des exigences suivantes:
> a) des règles restrictives en ce qui concerne la participation effective à d'autres systèmes de paiement;
> b) des règles établissant des discriminations entre les prestataires de services de paiement agréés ou entre les prestataires de services de paiement enregistrés en ce qui concerne les droits, obligations et avantages des participants;
> c) des restrictions fondées sur la forme sociale.
> 2. Le paragraphe 1 ne s'applique pas:
> a) aux systèmes de paiement désignés en application de la directive 98/26/CE;
> b) aux systèmes de paiement exclusivement composés de prestataires de services de paiement appartenant à un groupe.
> Aux fins du premier alinéa, point a), les États membres veillent à ce que, lorsqu'un participant à un système désigné permet à un prestataire de services de paiement agréé ou enregistré qui n'est pas un participant au système de transmettre des ordres de transfert via ledit système, ce participant offre la même possibilité, sur demande, de manière objective, proportionnée et non discriminatoire, aux autres prestataires de services de paiement agréés ou enregistrés, conformément au paragraphe 1.
> Le participant communique au prestataire de services de paiement demandeur les raisons de tout refus.


**`DSP2-art-68#0`** — DSP2, article 68 — Limitation de l'utilisation des instruments de paiement et de l'accès des prestataires de services de paiement aux comptes de paiement

> 1. Lorsqu'un instrument de paiement spécifique est utilisé aux fins de donner le consentement, le payeur et le prestataire de services de paiement peuvent convenir de limites de dépenses pour les opérations de paiement exécutées au moyen dudit instrument de paiement.
> 2. Si le contrat-cadre le prévoit, le prestataire de services de paiement peut se réserver le droit de bloquer l'instrument de paiement, pour des raisons objectivement motivées ayant trait à la sécurité de l'instrument de paiement, à une présomption d'utilisation non autorisée ou frauduleuse de l'instrument de paiement ou, s'il s'agit d'un instrument de paiement doté d'une ligne de crédit, au risque sensiblement accru que le payeur soit dans l'incapacité de s'acquitter de son obligation de paiement.
> 3. Dans ces cas, le prestataire de services de paiement informe le payeur, de la manière convenue, du blocage de l'instrument de paiement et des raisons de ce blocage, si possible avant que l'instrument de paiement ne soit bloqué et au plus tard immédiatement après, à moins que le fait de fournir cette information ne soit pas acceptable pour des raisons de sécurité objectivement justifiées ou soit interdit en vertu d'une autre disposition du droit de l'Union ou de droit national pertinente.
> 4. Le prestataire de services de paiement débloque l'instrument de paiement ou remplace celui-ci par un nouvel instrument de paiement dès lors que les raisons justifiant le blocage n'existent plus.
> 5. Un prestataire de services de paiement gestionnaire du compte peut refuser à un prestataire de services d'information sur les comptes ou à un prestataire de services d'initiation de paiement l'accès à un compte de paiement pour des raisons objectivement motivées et documentées liées à un accès non autorisé ou frauduleux au compte de paiement de la part dudit prestataire de services d'information sur les comptes ou dudit prestataire de services d'initiation de paiement, y compris l'initiation non autorisée ou frauduleuse d'une opération de paiement. Dans ces cas, le prestataire de services de paiement gestionnaire du compte informe le payeur, de la manière convenue, du refus d'accès au compte de paiement et des raisons de ce refus. Cette information est, si possible, donnée au payeur avant que l'accès ne soit refusé et au plus tard immédiatement après ce refus, à moins que le fait de fournir cette information ne soit pas acceptable pour des raisons de sécurité objectivement justifiées ou soit interdit en vertu d'une autre disposition du droit de l'Union ou de droit national pertinente.
> Le prestataire de services de paiement gestionnaire du compte permet l'accès au compte de paiement dès lors que les raisons justifiant le refus n'existent plus.


---

## q10-eu-passport (medium)

**Question :** Agréée comme établissement de paiement en France, mon entreprise veut proposer ses services de paiement en Allemagne : faut-il un nouvel agrément ou une simple formalité ?

**Note de l'auteur :** Two correct passages, either one carries the core answer: article 11(9) states the authorisation is valid in all Member States, article 28 gives the notification procedure through the home authority. Audit applied: 'comme établissement de paiement' added (credit institutions follow another regime), and 28#1 (the decision step and start date of the same procedure) is acceptable. The decoys are the next articles in the same chapter (supervision of passported activity, non-compliance measures).


### Passages attendus (expected)


**`DSP2-art-11#1`** — DSP2, article 11 — Octroi de l'agrément

> 6. Les autorités compétentes refusent d'octroyer l'agrément si, compte tenu du besoin de garantir une gestion saine et prudente de l'établissement de paiement, elles ne sont pas convaincues que les actionnaires ou associés qui y détiennent une participation qualifiée présentent les qualités requises.
> 7. Lorsque des liens étroits au sens de l'article 4, paragraphe 1, point 38), du règlement (UE) n° 575/2013 existent entre l'établissement de paiement et d'autres personnes physiques ou morales, les autorités compétentes n'accordent l'agrément que si ces liens n'entravent pas le bon exercice de leur mission de surveillance.
> 8. Les autorités compétentes accordent l'agrément uniquement si les dispositions législatives, réglementaires ou administratives d'un pays tiers dont relèvent une ou plusieurs personnes physiques ou morales avec lesquelles l'établissement de paiement a des liens étroits, ou des difficultés tenant à l'application de ces dispositions législatives, réglementaires ou administratives, n'entravent pas le bon exercice de leur mission de surveillance.
> 9. L'agrément est valable dans tous les États membres et il autorise l'établissement de paiement à fournir les services de paiement qui sont couverts par l'agrément dans l'ensemble de l'Union, conformément au régime de libre prestation de services ou au régime de liberté d'établissement.


**`DSP2-art-28#0`** — DSP2, article 28 — Demande d'exercice du droit d'établissement et de la liberté de prestation de services

> 1. Tout établissement de paiement agréé souhaitant fournir des services de paiement pour la première fois dans un État membre autre que son État membre d'origine, en vertu du droit d'établissement ou de la liberté de prestation de services, communique les informations suivantes aux autorités compétentes de son État membre d'origine:
> a) son nom, son adresse et, le cas échéant, son numéro d'agrément;
> b) le ou les États membres dans lesquels il envisage d'exercer ses activités;
> c) le ou les services de paiement qui seront fournis;
> d) lorsque l'établissement de paiement entend avoir recours à un agent, les informations visées à l'article 19, paragraphe 1;
> e) lorsque l'établissement de paiement entend avoir recours à une succursale, les informations visées à l'article 5, paragraphe 1, points b) et e), en ce qui concerne l'activité de prestation de services de paiement dans l'État membre d'accueil, une description de la structure organisationnelle de la succursale et l'identité des personnes responsables de la direction de la succursale.
> Lorsque l'établissement de paiement entend externaliser des fonctions opérationnelles de services de paiement vers d'autres entités dans l'État membre d'accueil, il informe les autorités compétentes de son État membre d'origine en conséquence.
> 2. Dans un délai d'un mois suivant la réception de l'ensemble des informations visées au paragraphe 1, les autorités compétentes de l'État membre d'origine les envoient aux autorités compétentes de l'État membre d'accueil.
> Dans un délai d'un mois suivant la réception des informations des autorités compétentes de l'État membre d'origine, les autorités compétentes de l'État membre d'accueil évaluent ces informations et communiquent aux autorités de l'État membre d'origine les informations pertinentes en rapport avec la fourniture de services de paiement envisagée par l'établissement de paiement concerné en vertu du droit d'établissement ou de la liberté de prestation de services. Les autorités compétentes de l'État membre d'accueil communiquent, en particulier, aux autorités de l'État membre d'origine tout motif raisonnable de préoccupation, en liaison avec le projet d'utiliser un agent ou d'établir une succursale, en ce qui concerne le blanchiment de capitaux ou le financement du terrorisme au sens de la directive (UE) 2015/849.
> Lorsque les autorités compétentes de l'État membre d'origine ne sont pas d'accord avec l'évaluation des autorités compétentes de l'État membre d'accueil, elles communiquent à ces dernières les raisons de leur décision.
> Si, notamment compte tenu des informations reçues des autorités compétentes de l'État membre d'accueil, l'évaluation des autorités compétentes de l'État membre d'origine n'est pas favorable, ces dernières refusent d'enregistrer l'agent ou la succursale, ou révoquent l'enregistrement s'il a déjà été fait.


### Références tolérées (acceptable)


**`DSP2-art-28#1`** — DSP2, article 28 — Demande d'exercice du droit d'établissement et de la liberté de prestation de services

> 3. Dans un délai de trois mois suivant la réception des informations visées au paragraphe 1, les autorités compétentes de l'État membre d'origine communiquent leur décision aux autorités compétentes de l'État membre d'accueil et à l'établissement de paiement.
> Dès l'inscription dans le registre visé à l'article 14, l'agent ou la succursale peut commencer à exercer ses activités dans l'État membre d'accueil concerné.
> L'établissement de paiement informe les autorités compétentes de l'État membre d'origine de la date à laquelle il commence à exercer ses activités par l'intermédiaire de l'agent ou de la succursale dans l'États membres d'accueil concerné. Les autorités compétentes de l'État membre d'origine informent les autorités compétentes de l'État membre d'accueil en conséquence.
> 4. L'établissement de paiement informe sans retard injustifié les autorités compétentes de l'État membre d'origine de tout changement significatif concernant les informations communiquées conformément au paragraphe 1, y compris des agents supplémentaires, des succursales ou des entités vers lesquelles des activités sont externalisées dans les États membres d'accueil où il exerce ses activités. La procédure prévue aux paragraphes 2 et 3 est applicable.
> 5. L'ABE élabore des projets de normes techniques de réglementation qui précisent le cadre de la coopération et de l'échange d'informations entre les autorités compétentes de l'État membre d'origine et de l'État membre d'accueil conformément au présent article. Ces projets de normes techniques de réglementation précisent la méthode, les moyens et les modalités détaillées applicables à la coopération concernant la communication d'informations relatives aux établissements de paiement exerçant leurs activités sur une base transfrontalière, et notamment le périmètre et le traitement des informations à soumettre, et comprennent une terminologie commune et des modèles de notification afin de garantir un processus de notification cohérent et efficace.
> L'ABE soumet ces projets de normes techniques de réglementation à la Commission d'ici au 13 janvier 2018..
> La Commission est habilitée à adopter les normes techniques de réglementation visées au premier alinéa, conformément aux articles 10 à 14 du règlement (UE) n° 1093/2010.


### Leurres surveillés (decoys)


**`DSP2-art-29#0`** — DSP2, article 29 — Surveillance des établissements de paiement exerçant le droit d'établissement et la liberté de prestation de services

> 1. Pour pouvoir exercer les contrôles et prendre les mesures nécessaires prévues dans présent titre et dans les dispositions de droit national transposant les titres III et IV, conformément à l'article 100, paragraphe 4, concernant un agent ou une succursale d'un établissement de paiement situé sur le territoire d'un autre État membre, les autorités compétentes de l'État membre d'origine coopèrent avec les autorités compétentes de l'État membre d'accueil.
> Au titre de la coopération prévue au premier alinéa, les autorités compétentes de l'État membre d'origine informent les autorités compétentes de l'État membre d'accueil lorsqu'elles ont l'intention de procéder à une inspection sur place sur le territoire de ce dernier.
> Les autorités compétentes de l'État membre d'origine peuvent toutefois déléguer aux autorités compétentes de l'État membre d'accueil la tâche de procéder à des inspections sur place dans l'établissement concerné.
> 2. Les autorités compétentes des États membres d'accueil peuvent exiger que les établissements de paiement ayant des agents ou des succursales sur leur territoire leur adressent un rapport périodique sur les activités exercées sur leur territoire.
> Ces rapports sont exigés à des fins d'information ou de statistiques et, dans la mesure où les agents ou les succursales exercent les activités de prestation de services de paiement en vertu du droit d'établissement, pour vérifier le respect des dispositions de droit national transposant les titres III et IV. Ces agents et succursales sont soumis à des exigences de secret professionnel au moins équivalentes à celles visées à l'article 24.
> 3. Les autorités compétentes se communiquent mutuellement toute information essentielle et/ou pertinente, notamment en cas d'infraction ou de présomptions d'infraction de la part d'un agent ou d'une succursale, et lorsque ces infractions se produisent dans le cadre de l'exercice de la liberté de prestation de service. À cet égard, les autorités compétentes transmettent, sur demande, toute information pertinente et, de leur propre initiative, toute information essentielle, y compris concernant le respect, par l'établissement de paiement, des conditions prévues à l'article 11, paragraphe 3.
> 4. Les États membres peuvent exiger des établissements de paiement qui exercent leurs activités sur leur territoire par l'intermédiaire d'agents en vertu du droit d'établissement et dont l'administration centrale est située dans un autre État membre qu'ils désignent un point de contact central sur leur territoire, afin d'assurer une bonne communication et une bonne information concernant la conformité avec les titres III et IV, sans préjudice de toute disposition relative à la lutte contre le blanchiment de capitaux et le financement du terrorisme, et afin de faciliter la surveillance par les autorités compétentes de l'État membre d'origine et des États membres d'accueil, notamment en fournissant à celles-ci, à leur demande, des documents et des informations.


**`DSP2-art-30#0`** — DSP2, article 30 — Mesures en cas de non-conformité, y compris mesures conservatoires

> 1. Sans préjudice de la responsabilité des autorités compétentes de l'État membre d'origine, lorsque l'autorité compétente de l'État membre d'accueil constate qu'un établissement de paiement ayant des agents ou des succursales sur son territoire ne se conforme pas au présent titre ou au droit national transposant les titres III et IV, elle informe sans tarder l'autorité compétente de l'État membre d'origine.
> L'autorité compétente de l'État membre d'origine, après avoir évalué les informations reçues conformément au premier alinéa, prend sans retard injustifié toutes les mesures appropriées pour faire en sorte que l'établissement de paiement concerné mette fin à cette situation irrégulière. L'autorité compétente de l'État membre d'origine communique ces mesures sans tarder à l'autorité compétente de l'État membre d'accueil et aux autorités compétentes de tout autre État membre concerné.
> 2. Dans des situations d'urgence, lorsqu'une action immédiate est nécessaire pour remédier à une menace grave pesant sur les intérêts collectifs des utilisateurs de services de paiement dans l'État membre d'accueil, les autorités compétentes de l'État membre d'accueil peuvent prendre des mesures conservatoires, parallèlement à la coopération transfrontalière entre autorités compétentes et dans l'attente des mesures à prendre par les autorités compétentes de l'État membre d'origine conformément à l'article 29.
> 3. Toute mesure conservatoire prise en vertu du paragraphe 2 doit être appropriée et proportionnée à sa finalité de protection contre une menace grave pesant sur les intérêts collectifs des utilisateurs de services de paiement dans l'État membre d'accueil. Elle n'a pas pour effet de privilégier les utilisateurs de services de paiement de l'établissement de paiement de l'État membre d'accueil par rapport aux utilisateurs de services de paiement de l'établissement de paiement des autres États membres.
> Les mesures conservatoires sont temporaires et prennent fin quand il a été remédié aux menaces graves constatées, y compris avec l'assistance des autorités compétentes de l'État membre d'origine ou de l'ABE, comme le prévoit l'article 27, paragraphe 1, ou en coopération avec celles-ci.
> 4. Lorsque cela est compatible avec la situation d'urgence, les autorités compétentes de l'État membre d'accueil informent les autorités compétentes de l'État membre d'origine et celles de tout autre État membre concerné, la Commission et l'ABE des mesures conservatoires prises en vertu du paragraphe 2 et de leur justification, préalablement et, en tout état de cause, sans retard injustifié.


---

## q11-record-retention (easy)

**Question :** Pendant combien de temps un établissement de paiement doit-il conserver ses enregistrements ?

**Note de l'auteur :** Answer: at least five years (article 21, one short paragraph — also a test of whether tiny chunks surface). Both decoys are duration lures: article 70 has 'dix-huit mois' (proof of notification), article 71 has 'treize mois' (dispute window). Audited OK.


### Passages attendus (expected)


**`DSP2-art-21#0`** — DSP2, article 21 — Archivage

> Les États membres exigent des établissements de paiement qu'ils conservent, pendant au moins cinq ans, aux fins du présent titre, tous les enregistrements appropriés, sans préjudice de la directive (UE) 2015/849 ou d'autres dispositions pertinentes du droit de l'Union.


### Leurres surveillés (decoys)


**`DSP2-art-70#0`** — DSP2, article 70 — Obligations du prestataire de services de paiement liées aux instruments de paiement

> 1. Le prestataire de services de paiement qui émet un instrument de paiement:
> a) s'assure que les données de sécurité personnalisées ne sont pas accessibles à d'autres parties que l'utilisateur de services de paiement qui est autorisé à utiliser cet instrument, sans préjudice des obligations de l'utilisateur de services de paiement énoncées à l'article 69;
> b) s'abstient d'envoyer tout instrument de paiement non sollicité, sauf dans le cas où un instrument de paiement déjà donné à l'utilisateur de services de paiement doit être remplacé;
> c) veille à la disponibilité, à tout moment, de moyens appropriés permettant à l'utilisateur de services de paiement de procéder à la notification prévue à l'article 69, paragraphe 1, point b), ou de demander le déblocage de l'instrument de paiement conformément à l'article 68, paragraphe 4; le prestataire de services de paiement fournit sur demande à l'utilisateur de services de paiement, pendant dix-huit mois à compter de la notification, les moyens de prouver que ce dernier a bien procédé à cette notification;
> d) fournit à l'utilisateur de services de paiement la possibilité de procéder à la notification prévue à l'article 69, paragraphe 1, point b), à titre gratuit et ne facture, éventuellement, que les coûts de remplacement directement imputables à cet instrument de paiement;
> e) empêche toute utilisation de l'instrument de paiement après une notification effectuée en application de l'article 69, paragraphe 1, point b).
> 2. Le prestataire de services de paiement supporte le risque lié à l'envoi à l'utilisateur de services de paiement d'un instrument de paiement ou de toute donnée de sécurité personnalisée relative à celui-ci.


**`DSP2-art-71#0`** — DSP2, article 71 — Notification et correction des opérations de paiement non autorisées ou mal exécutées

> 1. L'utilisateur de services de paiement n'obtient du prestataire de services de paiement la correction d'une opération de paiement non autorisée ou mal exécutée que si l'utilisateur de services de paiement en informe sans retard injustifié le prestataire de services de paiement au moment où il constate une telle opération donnant lieu à une réclamation, y compris au titre de l'article 89, et au plus tard dans un délai de treize mois suivant la date de débit.
> Les délais de notification fixés au premier alinéa ne s'appliquent pas lorsque le prestataire de services de paiement n'a pas fourni ou mis à disposition les informations relatives à cette opération de paiement conformément au titre III.
> 2. Lorsqu'un prestataire de services d'initiation de paiement intervient, l'utilisateur de services de paiement obtient la correction par le prestataire de services de paiement gestionnaire du compte dans les conditions prévues au paragraphe 1 du présent article, sans préjudice de l'article 73, paragraphe 2, et de l'article 89, paragraphe 1.


---

## q12-account-closure-fees (easy)

**Question :** Je veux clôturer le compte que j'ai ouvert il y a deux ans, la banque peut-elle me facturer des frais de résiliation ?

**Note de l'auteur :** Article 55(2): termination is free unless the contract has run less than six months — two years means free. The question itself contains 'résiliation', so the lexical bridge is direct (audit nuance applied: easier than first labelled, downgraded from medium). Decoy 54 is the sibling (contract modification), decoy 62 the general fees article.


### Passages attendus (expected)


**`DSP2-art-55#0`** — DSP2, article 55 — Résiliation

> 1. L'utilisateur de services de paiement peut résilier le contrat-cadre à tout moment à moins que les parties ne soient convenues d'un délai de préavis. Ce délai n'est pas supérieur à un mois.
> 2. La résiliation du contrat-cadre n'entraîne aucun frais pour l'utilisateur de services de paiement, sauf si le contrat est en vigueur depuis moins de six mois. Tous frais de résiliation du contrat-cadre doivent être appropriés et correspondre aux coûts.
> 3. Si le contrat-cadre le prévoit, le prestataire de services de paiement peut résilier un contrat-cadre conclu pour une durée indéterminée, moyennant un préavis d'au moins deux mois selon les modalités prévues à l'article 51, paragraphe 1.
> 4. Les frais régulièrement imputés pour la prestation de services de paiement ne sont dus par l'utilisateur de services de paiement qu'au prorata de la période échue à la date de résiliation du contrat. S'ils ont été payés à l'avance, ces frais sont remboursés au prorata.
> 5. Les dispositions du présent article sont sans préjudice des dispositions législatives et réglementaires des États membres qui régissent le droit pour les parties de déclarer le contrat-cadre inexécutoire ou nul.
> 6. Les États membres peuvent prévoir des dispositions plus favorables pour les utilisateurs de services de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-54#0`** — DSP2, article 54 — Modification des conditions du contrat-cadre

> 1. Toute modification du contrat-cadre ou des informations et conditions prévues à l'article 52 est proposée par le prestataire de services de paiement selon les modalités prévues à l'article 51, paragraphe 1, et au plus tard deux mois avant la date proposée pour son entrée en vigueur. L'utilisateur de services de paiement peut accepter ou rejeter la modification avant la date proposée pour son entrée en vigueur.
> Le cas échéant, conformément à l'article 52, point 6) a), le prestataire de services de paiement informe l'utilisateur de services de paiement qu'il est réputé avoir accepté la modification s'il n'a pas notifié au prestataire de services de paiement, avant la date d'entrée en vigueur proposée de cette modification, qu'il ne l'acceptait pas. Le prestataire de services de paiement informe également l'utilisateur de services de paiement que, au cas où ledit utilisateur rejette la modification, l'utilisateur de services de paiement a le droit de résilier le contrat-cadre sans frais et avec effet à tout moment jusqu'à la date à laquelle la modification aurait été appliquée.
> 2. Les modifications des taux d'intérêt ou de change peuvent s'appliquer immédiatement et sans préavis, à condition que le contrat-cadre prévoie ce droit et que les modifications des taux d'intérêt ou de change se fondent sur les taux d'intérêt ou de change de référence convenus conformément à l'article 52, point 3) b) et c). L'utilisateur de services de paiement est informé le plus rapidement possible de toute modification du taux d'intérêt, selon les modalités prévues à l'article 51, paragraphe 1, à moins que les parties ne soient convenues d'une fréquence ou de modalités particulières en matière de fourniture ou de mise à disposition des informations. Néanmoins, les modifications des taux d'intérêt ou de change peuvent être appliquées sans préavis si elles sont plus favorables aux utilisateurs de services de paiement.
> 3. Les modifications des taux d'intérêt ou de change appliqués aux opérations de paiement sont mises en œuvre et calculées d'une manière neutre qui n'établit pas de discrimination à l'encontre des utilisateurs de services de paiement.


**`DSP2-art-62#0`** — DSP2, article 62 — Frais applicables

> 1. Le prestataire de services de paiement n'impute pas de frais à l'utilisateur de services de paiement pour l'accomplissement de ses obligations d'information ni pour l'exécution des mesures correctives et préventives en vertu du présent titre, sauf disposition contraire de l'article 79, paragraphe 1, de l'article 80, paragraphe 5, et de l'article 88, paragraphe 2. Ces frais sont convenus entre l'utilisateur de services de paiement et le prestataire de services de paiement et sont appropriés et correspondent aux coûts réels supportés par le prestataire de services de paiement.
> 2. Les États membres exigent que, pour les opérations de paiement effectuées à l'intérieur de l'Union, lorsque le prestataire de services de paiement du payeur et celui du bénéficiaire sont tous deux situés dans l'Union ou lorsque l'unique prestataire de services de paiement intervenant dans l'opération de paiement est situé dans l'Union, le bénéficiaire paie les frais prélevés par son prestataire de services de paiement et que le payeur paie les frais prélevés par le sien.
> 3. Le prestataire de services de paiement n'empêche pas le bénéficiaire d'appliquer des frais, ou de proposer une réduction au payeur, ou de l'orienter d'une autre manière vers l'utilisation d'un instrument de paiement donné. Les frais appliqués ne peuvent dépasser les coûts directs supportés par le bénéficiaire pour l'utilisation de cet instrument de paiement.
> 4. En tout état de cause, les États membres font en sorte que le bénéficiaire ne puisse appliquer des frais au titre de l'utilisation d'instruments de paiement pour lesquels les commissions d'interchange sont réglementées par le chapitre II du règlement (UE) 2015/751 et pour les services de paiement auxquels s'applique le règlement (UE) n° 260/2012.
> 5. Les États membres peuvent interdire ou limiter le droit du bénéficiaire d'appliquer des frais compte tenu de la nécessité d'encourager la concurrence et de favoriser l'utilisation de moyens de paiement efficaces.


---

## q13-terms-change-notice (medium)

**Question :** Ma banque augmente ses tarifs, combien de temps à l'avance doit-elle me prévenir ?

**Note de l'auteur :** Answer: at the latest two months before the proposed date (article 54(1)), and silence can count as acceptance. The 54(2) immediate-change exception covers interest and exchange rates, not fees. Decoy 55(3) contains the same 'deux mois' as the provider-side termination notice — same figure, different meaning. Audited OK.


### Passages attendus (expected)


**`DSP2-art-54#0`** — DSP2, article 54 — Modification des conditions du contrat-cadre

> 1. Toute modification du contrat-cadre ou des informations et conditions prévues à l'article 52 est proposée par le prestataire de services de paiement selon les modalités prévues à l'article 51, paragraphe 1, et au plus tard deux mois avant la date proposée pour son entrée en vigueur. L'utilisateur de services de paiement peut accepter ou rejeter la modification avant la date proposée pour son entrée en vigueur.
> Le cas échéant, conformément à l'article 52, point 6) a), le prestataire de services de paiement informe l'utilisateur de services de paiement qu'il est réputé avoir accepté la modification s'il n'a pas notifié au prestataire de services de paiement, avant la date d'entrée en vigueur proposée de cette modification, qu'il ne l'acceptait pas. Le prestataire de services de paiement informe également l'utilisateur de services de paiement que, au cas où ledit utilisateur rejette la modification, l'utilisateur de services de paiement a le droit de résilier le contrat-cadre sans frais et avec effet à tout moment jusqu'à la date à laquelle la modification aurait été appliquée.
> 2. Les modifications des taux d'intérêt ou de change peuvent s'appliquer immédiatement et sans préavis, à condition que le contrat-cadre prévoie ce droit et que les modifications des taux d'intérêt ou de change se fondent sur les taux d'intérêt ou de change de référence convenus conformément à l'article 52, point 3) b) et c). L'utilisateur de services de paiement est informé le plus rapidement possible de toute modification du taux d'intérêt, selon les modalités prévues à l'article 51, paragraphe 1, à moins que les parties ne soient convenues d'une fréquence ou de modalités particulières en matière de fourniture ou de mise à disposition des informations. Néanmoins, les modifications des taux d'intérêt ou de change peuvent être appliquées sans préavis si elles sont plus favorables aux utilisateurs de services de paiement.
> 3. Les modifications des taux d'intérêt ou de change appliqués aux opérations de paiement sont mises en œuvre et calculées d'une manière neutre qui n'établit pas de discrimination à l'encontre des utilisateurs de services de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-55#0`** — DSP2, article 55 — Résiliation

> 1. L'utilisateur de services de paiement peut résilier le contrat-cadre à tout moment à moins que les parties ne soient convenues d'un délai de préavis. Ce délai n'est pas supérieur à un mois.
> 2. La résiliation du contrat-cadre n'entraîne aucun frais pour l'utilisateur de services de paiement, sauf si le contrat est en vigueur depuis moins de six mois. Tous frais de résiliation du contrat-cadre doivent être appropriés et correspondre aux coûts.
> 3. Si le contrat-cadre le prévoit, le prestataire de services de paiement peut résilier un contrat-cadre conclu pour une durée indéterminée, moyennant un préavis d'au moins deux mois selon les modalités prévues à l'article 51, paragraphe 1.
> 4. Les frais régulièrement imputés pour la prestation de services de paiement ne sont dus par l'utilisateur de services de paiement qu'au prorata de la période échue à la date de résiliation du contrat. S'ils ont été payés à l'avance, ces frais sont remboursés au prorata.
> 5. Les dispositions du présent article sont sans préjudice des dispositions législatives et réglementaires des États membres qui régissent le droit pour les parties de déclarer le contrat-cadre inexécutoire ou nul.
> 6. Les États membres peuvent prévoir des dispositions plus favorables pour les utilisateurs de services de paiement.


**`DSP2-art-51#0`** — DSP2, article 51 — Informations générales préalables

> 1. Les États membres exigent que, bien avant que l'utilisateur de services de paiement ne soit lié par un contrat-cadre ou une offre, le prestataire de services de paiement lui fournisse, sur support papier ou sur un autre support durable, les informations et les conditions prévues à l'article 52. Ces informations et conditions sont fournies dans des termes aisément compréhensibles et sous une forme claire et compréhensible, dans une langue officielle de l'État membre dans lequel le service de paiement est proposé ou dans toute autre langue convenue par les parties.
> 2. Si, à la demande de l'utilisateur de services de paiement, le contrat-cadre est conclu par un moyen de communication à distance ne permettant pas au prestataire de services de paiement de se conformer au paragraphe 1, ce dernier satisfait aux obligations découlant dudit paragraphe immédiatement après la conclusion du contrat-cadre.
> 3. Il est également possible de s'acquitter des obligations découlant du paragraphe 1 du présent article en fournissant une copie du projet de contrat-cadre comportant les informations et les conditions prévues à l'article 52.


---

## q14-monthly-statement-fee (medium)

**Question :** Ma banque peut-elle me facturer la mise à disposition mensuelle, prévue au contrat, de la liste de mes paiements sortants ?

**Note de l'auteur :** Audit reformulation applied: the former wording ('relevé mensuel', 'édition') let decoy 58 be partially right (a statement also lists credits, where the client is payee) and brushed article 40(2) fees for off-contract channels. Now payer-side only and in-contract: article 57(2) makes the agreed monthly provision free for the payer (note 57(2) is a right the payer invokes, 57(3) a Member-State option), article 40(1) is the general no-fee rule. Decoy 58 is back to a clean payee-side mirror. Decoy 62(1) also bans information fees but for Title IV duties — only the title membership separates it from article 40, which the chunk does not show: a strong retrieval decoy, and a known blind spot for the generation judge.


### Passages attendus (expected)


**`DSP2-art-57#0`** — DSP2, article 57 — Informations destinées au payeur concernant les opérations de paiement individuelles

> 1. Après que le montant d'une opération de paiement individuelle a été débité du compte du payeur ou, lorsque le payeur n'utilise pas de compte de paiement, après réception de l'ordre de paiement, le prestataire de services de paiement du payeur fournit à celui-ci, sans tarder et selon les modalités prévues à l'article 51, paragraphe 1, l'ensemble des informations suivantes:
> a) une référence permettant au payeur d'identifier chaque opération de paiement et, le cas échéant, les informations relatives au bénéficiaire;
> b) le montant de l'opération de paiement exprimé dans la devise dans laquelle le compte de paiement du payeur est débité ou dans la devise utilisée dans l'ordre de paiement;
> c) le montant de tous les frais appliqués à l'opération de paiement et, le cas échéant, la ventilation des montants de ces frais, ou l'intérêt dû par le payeur;
> d) le cas échéant, le taux de change appliqué à l'opération de paiement par le prestataire de services de paiement du payeur et le montant de l'opération de paiement après cette conversion monétaire;
> e) la date de valeur du débit ou la date de réception de l'ordre de paiement.
> 2. Tout contrat-cadre prévoit une condition selon laquelle le payeur peut demander que les informations visées au paragraphe 1 soient fournies ou mises à disposition périodiquement, au moins une fois par mois, gratuitement et selon des modalités convenues qui permettent au bénéficiaire de les stocker et de les reproduire à l'identique.
> 3. Toutefois, les États membres peuvent exiger que les prestataires de services de paiement fournissent ces informations sur support papier ou sur un autre support durable au moins une fois par mois gratuitement.


**`DSP2-art-40#0`** — DSP2, article 40 — Frais d'information

> 1. Le prestataire de services de paiement n'impute pas de frais à l'utilisateur de services de paiement pour lui fournir des informations en vertu du présent titre.
> 2. Le prestataire de services de paiement et l'utilisateur de services de paiement peuvent d'un commun accord fixer les frais pour des informations supplémentaires, ou communiquées de manière plus fréquente, ou transmises par d'autres moyens de communication que ceux prévus par le contrat-cadre, et fournies à la demande de l'utilisateur de services de paiement.
> 3. Lorsque le prestataire de services de paiement peut, conformément au paragraphe 2, imputer des frais pour la communication d'informations, ceux-ci sont raisonnables et correspondent aux coûts réels supportés par le prestataire de services de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-62#0`** — DSP2, article 62 — Frais applicables

> 1. Le prestataire de services de paiement n'impute pas de frais à l'utilisateur de services de paiement pour l'accomplissement de ses obligations d'information ni pour l'exécution des mesures correctives et préventives en vertu du présent titre, sauf disposition contraire de l'article 79, paragraphe 1, de l'article 80, paragraphe 5, et de l'article 88, paragraphe 2. Ces frais sont convenus entre l'utilisateur de services de paiement et le prestataire de services de paiement et sont appropriés et correspondent aux coûts réels supportés par le prestataire de services de paiement.
> 2. Les États membres exigent que, pour les opérations de paiement effectuées à l'intérieur de l'Union, lorsque le prestataire de services de paiement du payeur et celui du bénéficiaire sont tous deux situés dans l'Union ou lorsque l'unique prestataire de services de paiement intervenant dans l'opération de paiement est situé dans l'Union, le bénéficiaire paie les frais prélevés par son prestataire de services de paiement et que le payeur paie les frais prélevés par le sien.
> 3. Le prestataire de services de paiement n'empêche pas le bénéficiaire d'appliquer des frais, ou de proposer une réduction au payeur, ou de l'orienter d'une autre manière vers l'utilisation d'un instrument de paiement donné. Les frais appliqués ne peuvent dépasser les coûts directs supportés par le bénéficiaire pour l'utilisation de cet instrument de paiement.
> 4. En tout état de cause, les États membres font en sorte que le bénéficiaire ne puisse appliquer des frais au titre de l'utilisation d'instruments de paiement pour lesquels les commissions d'interchange sont réglementées par le chapitre II du règlement (UE) 2015/751 et pour les services de paiement auxquels s'applique le règlement (UE) n° 260/2012.
> 5. Les États membres peuvent interdire ou limiter le droit du bénéficiaire d'appliquer des frais compte tenu de la nécessité d'encourager la concurrence et de favoriser l'utilisation de moyens de paiement efficaces.


**`DSP2-art-58#0`** — DSP2, article 58 — Informations destinées au bénéficiaire concernant les opérations de paiement individuelles

> 1. Après avoir exécuté une opération de paiement individuelle, le prestataire de services de paiement du bénéficiaire fournit à celui-ci, sans tarder et selon les modalités prévues à l'article 51, paragraphe 1, l'ensemble des informations suivantes:
> a) une référence permettant au bénéficiaire d'identifier l'opération de paiement et le payeur, ainsi que toute information communiquée lors de l'opération de paiement;
> b) le montant de l'opération de paiement exprimé dans la devise dans laquelle le compte de paiement du bénéficiaire est crédité;
> c) le montant de tous les frais appliqués à l'opération de paiement et, le cas échéant, la ventilation des montants de ces frais, ou l'intérêt dû par le bénéficiaire;
> d) le cas échéant, le taux de change appliqué à l'opération de paiement par le prestataire de services de paiement du bénéficiaire et le montant de l'opération de paiement avant cette conversion monétaire;
> e) la date de valeur du crédit.
> 2. Un contrat-cadre peut prévoir une condition selon laquelle les informations visées au paragraphe 1 doivent être fournies ou mises à disposition périodiquement, au moins une fois par mois, et selon des modalités convenues qui permettent au payeur de les stocker et de les reproduire à l'identique.
> 3. Toutefois, les États membres peuvent exiger que les prestataires de services de paiement fournissent ces informations sur support papier ou sur un autre support durable au moins une fois par mois gratuitement.


---

## q15-card-surcharge (hard)

**Question :** Un commerçant en ligne ajoute 1 euro de frais quand je paie avec ma carte bancaire classique, en a-t-il le droit ?

**Note de l'auteur :** Audit nuance applied: on the corpus alone the answer is CONDITIONAL, and the judge must accept it as such — article 62(4) bans surcharging for instruments whose interchange fees are regulated by règlement 2015/751, but nothing in the corpus says a 'carte bancaire classique' is one of them (that mapping is external knowledge); otherwise 62(3) caps the surcharge at the payee's direct costs and 62(5) lets Member States ban it. The trap remains decoy 60, which reads as if surcharging were fine provided the payer is informed: 60 governs the information duty, 62 the right itself.


### Passages attendus (expected)


**`DSP2-art-62#0`** — DSP2, article 62 — Frais applicables

> 1. Le prestataire de services de paiement n'impute pas de frais à l'utilisateur de services de paiement pour l'accomplissement de ses obligations d'information ni pour l'exécution des mesures correctives et préventives en vertu du présent titre, sauf disposition contraire de l'article 79, paragraphe 1, de l'article 80, paragraphe 5, et de l'article 88, paragraphe 2. Ces frais sont convenus entre l'utilisateur de services de paiement et le prestataire de services de paiement et sont appropriés et correspondent aux coûts réels supportés par le prestataire de services de paiement.
> 2. Les États membres exigent que, pour les opérations de paiement effectuées à l'intérieur de l'Union, lorsque le prestataire de services de paiement du payeur et celui du bénéficiaire sont tous deux situés dans l'Union ou lorsque l'unique prestataire de services de paiement intervenant dans l'opération de paiement est situé dans l'Union, le bénéficiaire paie les frais prélevés par son prestataire de services de paiement et que le payeur paie les frais prélevés par le sien.
> 3. Le prestataire de services de paiement n'empêche pas le bénéficiaire d'appliquer des frais, ou de proposer une réduction au payeur, ou de l'orienter d'une autre manière vers l'utilisation d'un instrument de paiement donné. Les frais appliqués ne peuvent dépasser les coûts directs supportés par le bénéficiaire pour l'utilisation de cet instrument de paiement.
> 4. En tout état de cause, les États membres font en sorte que le bénéficiaire ne puisse appliquer des frais au titre de l'utilisation d'instruments de paiement pour lesquels les commissions d'interchange sont réglementées par le chapitre II du règlement (UE) 2015/751 et pour les services de paiement auxquels s'applique le règlement (UE) n° 260/2012.
> 5. Les États membres peuvent interdire ou limiter le droit du bénéficiaire d'appliquer des frais compte tenu de la nécessité d'encourager la concurrence et de favoriser l'utilisation de moyens de paiement efficaces.


### Leurres surveillés (decoys)


**`DSP2-art-60#0`** — DSP2, article 60 — Informations relatives aux frais supplémentaires ou aux réductions

> 1. Lorsque, aux fins de l'utilisation d'un instrument de paiement donné, le bénéficiaire applique des frais ou offre une réduction, il en informe le payeur avant l'initiation de l'opération de paiement.
> 2. Lorsque, aux fins de l'utilisation d'un instrument de paiement donné, le prestataire de services de paiement ou une autre partie intervenant dans l'opération applique des frais, il en informe l'utilisateur de services de paiement avant l'initiation de l'opération de paiement.
> 3. Le payeur n'est tenu d'acquitter les frais visés aux paragraphes 1 et 2 que s'il a eu connaissance de leur montant total avant l'initiation de l'opération de paiement


**`DSP2-art-81#0`** — DSP2, article 81 — Montants transférés et montants reçus

> 1. Les États membres exigent du ou des prestataires de services de paiement du payeur, du ou des prestataires de services de paiement du bénéficiaire et des intermédiaires des prestataires de services de paiement qu'ils transfèrent le montant total de l'opération de paiement et s'abstiennent de prélever des frais sur le montant transféré.
> 2. Cependant, le bénéficiaire et le prestataire de services de paiement peuvent convenir que le prestataire concerné déduit ses frais du montant transféré avant d'en créditer le bénéficiaire. Dans ce cas, le montant total de l'opération de paiement et les frais sont séparés dans l'information donnée au bénéficiaire.
> 3. Si des frais autres que ceux visés au paragraphe 2 sont déduits du montant transféré, le prestataire de services de paiement du payeur veille à ce que le bénéficiaire reçoive le montant total de l'opération de paiement initiée par le payeur. Au cas où l'opération de paiement est initiée par ou par l'intermédiaire du bénéficiaire, le prestataire de services de paiement du bénéficiaire veille à ce que le bénéficiaire reçoive le montant total de l'opération de paiement.


---

## q16-unauthorised-refund-deadline (easy)

**Question :** Une opération que je n'ai jamais autorisée est passée sur mon compte, sous quel délai ma banque doit-elle me rembourser ?

**Note de l'auteur :** Audit reformulation applied: the former 'opération frauduleuse' was wrong in law — article 73 covers UNAUTHORISED operations, and a payment the client was tricked into authorising is fraudulent yet authorised. Answer: immediately, at the latest by the end of the next business day, unless fraud is suspected and reported in writing to the national authority. The reformulation shares 'autorisée' with the article, so difficulty drops to easy. Decoy 74 is the sibling (payer liability, 50 EUR), decoy 77 offers 'dix jours ouvrables' — a deadline lure from authorised-transaction refunds.


### Passages attendus (expected)


**`DSP2-art-73#0`** — DSP2, article 73 — Responsabilité du prestataire de services de paiement en cas d'opérations de paiement non autorisées

> 1. Les États membres veillent, sans préjudice de l'article 71, à ce que, en cas d'opération de paiement non autorisée, le prestataire de services de paiement du payeur rembourse au payeur le montant de cette opération immédiatement après avoir pris connaissance de l'opération ou après en avoir été informé, et en tout état de cause au plus tard à la fin du premier jour ouvrable suivant, sauf si le prestataire de services de paiement du payeur a de bonnes raisons de soupçonner une fraude et s'il communique ces raisons par écrit à l'autorité nationale concernée. Le cas échéant, le prestataire de services de paiement du payeur rétablit le compte de paiement débité dans l'état où il se serait trouvé si l'opération de paiement non autorisée n'avait pas eu lieu. Cela suppose par ailleurs que la date de valeur à laquelle le compte de paiement du payeur est crédité n'est pas postérieure à la date à laquelle il avait été débité.
> 2. Lorsque l'opération de paiement est initiée par l'intermédiaire d'un prestataire de services d'initiation de paiement, le prestataire de services de paiement gestionnaire du compte rembourse immédiatement, et en tout état de cause au plus tard à la fin du premier jour ouvrable suivant, le montant de l'opération de paiement non autorisée et, le cas échéant, rétablit le compte de paiement débité dans l'état où il se serait trouvé si l'opération de paiement non autorisée n'avait pas eu lieu.
> Si le prestataire de services d'initiation de paiement est responsable de l'opération de paiement non autorisée, il indemnise immédiatement le prestataire de services de paiement gestionnaire du compte, à sa demande, pour les pertes subies ou les sommes payées en raison du remboursement du payeur, y compris le montant de l'opération de paiement non autorisée. Conformément à l'article 72, paragraphe 1, c'est au prestataire de services d'initiation de paiement qu'incombe la charge de prouver que, pour ce qui le concerne, l'opération en question a été authentifiée et dûment enregistrée et qu'elle n'a pas été affectée par une déficience technique ou autre en relation avec le service de paiement qu'il doit assurer.
> 3. Une indemnisation financière complémentaire peut être déterminée conformément à la loi applicable au contrat conclu entre le payeur et le prestataire de services de paiement ou, le cas échéant, au contrat conclu entre le payeur et le prestataire de services d'initiation de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-74#0`** — DSP2, article 74 — Responsabilité du payeur en cas d'opérations de paiement non autorisées

> 1. Par dérogation à l'article 73, le payeur peut être tenu de supporter, jusqu'à concurrence de 50 EUR, les pertes liées à toute opération de paiement non autorisée consécutive à l'utilisation d'un instrument de paiement perdu ou volé ou au détournement d'un instrument de paiement.
> Le premier alinéa ne s'applique pas si:
> a) la perte, le vol ou le détournement d'un instrument de paiement ne pouvait être détecté par le payeur avant le paiement, sauf si le payeur a agi frauduleusement; ou
> b) la perte est due à des actes ou à une carence d'un salarié, d'un agent ou d'une succursale d'un prestataire de services de paiement ou d'une entité vers laquelle ses activités ont été externalisées.
> Le payeur supporte toutes les pertes occasionnées par des opérations de paiement non autorisées si ces pertes résultent d'un agissement frauduleux de la part du payeur ou du fait qu'il n'a pas satisfait, intentionnellement ou à la suite d'une négligence grave, à une ou à plusieurs des obligations qui lui incombent en vertu de l'article 69. Dans ce cas, le montant maximal visé au premier alinéa ne s'applique pas.
> Lorsque le payeur n'a pas agi de manière frauduleuse ni n'a manqué intentionnellement aux obligations qui lui incombent en vertu de l'article 69, les États membres peuvent limiter la responsabilité visée au présent paragraphe en tenant compte, notamment, de la nature des données de sécurité personnalisées et des circonstances particulières dans lesquelles l'instrument de paiement a été perdu, volé ou détourné.
> 2. Lorsque le prestataire de services de paiement du payeur n'exige pas une authentification forte du client, le payeur ne supporte aucune perte financière éventuelle à moins qu'il ait agi frauduleusement. Lorsque le bénéficiaire ou son prestataire de services de paiement n'accepte pas une authentification forte du client, il rembourse le préjudice financier causé au prestataire de services de paiement du payeur.
> 3. Sauf agissement frauduleux de sa part, le payeur ne supporte aucune conséquence financière résultant de l'utilisation d'un instrument de paiement perdu, volé ou détourné, survenue après la notification prévue à l'article 69, paragraphe 1, point b).
> Si le prestataire de services de paiement ne fournit pas de moyens appropriés permettant, à tout moment, la notification de la perte, du vol ou du détournement d'un instrument de paiement, conformément à l'article 70, paragraphe 1, point c), le payeur n'est pas tenu, sauf agissement frauduleux de sa part, de supporter les conséquences financières résultant de l'utilisation de cet instrument de paiement.


**`DSP2-art-77#0`** — DSP2, article 77 — Demandes de remboursement d'opérations de paiement initiées par ou par l'intermédiaire du bénéficiaire

> 1. Les États membres veillent à ce que le payeur puisse demander le remboursement, visé à l'article 76, d'une opération de paiement autorisée initiée par ou par l'intermédiaire du bénéficiaire pendant une période de huit semaines à compter de la date à laquelle les fonds ont été débités.
> 2. Dans un délai de dix jours ouvrables suivant la réception de la demande de remboursement, le prestataire de services de paiement soit rembourse le montant total de l'opération de paiement, soit justifie son refus de remboursement, en indiquant les organismes que le payeur peut alors saisir conformément aux articles 99 à 102 si le payeur n'accepte pas les raisons données.
> Le droit du prestataire de services de paiement, au titre du premier alinéa du présent paragraphe, de refuser le remboursement ne s'applique pas dans le cas visé à l'article 76, paragraphe 1, quatrième alinéa.


---

## q17-direct-debit-refund-window (medium)

**Question :** Mon prélèvement d'électricité est bien plus élevé que d'habitude, combien de temps ai-je pour en demander le remboursement ?

**Note de l'auteur :** Audit correction applied to this note: article 77(1) gives the eight-week window from the debit date and suffices for the question; article 76(1) is the complement — its two conditions govern the GENERAL case, but its fourth alinéa grants an UNCONDITIONAL refund right for direct debits under règlement 260/2012 (a euro electricity debit most likely is one). A judge must accept the unconditional-right answer; penalising it on the two conditions would be wrong. Decoy 71 ('treize mois') applies to UNauthorised transactions — this one is authorised.


### Passages attendus (expected)


**`DSP2-art-77#0`** — DSP2, article 77 — Demandes de remboursement d'opérations de paiement initiées par ou par l'intermédiaire du bénéficiaire

> 1. Les États membres veillent à ce que le payeur puisse demander le remboursement, visé à l'article 76, d'une opération de paiement autorisée initiée par ou par l'intermédiaire du bénéficiaire pendant une période de huit semaines à compter de la date à laquelle les fonds ont été débités.
> 2. Dans un délai de dix jours ouvrables suivant la réception de la demande de remboursement, le prestataire de services de paiement soit rembourse le montant total de l'opération de paiement, soit justifie son refus de remboursement, en indiquant les organismes que le payeur peut alors saisir conformément aux articles 99 à 102 si le payeur n'accepte pas les raisons données.
> Le droit du prestataire de services de paiement, au titre du premier alinéa du présent paragraphe, de refuser le remboursement ne s'applique pas dans le cas visé à l'article 76, paragraphe 1, quatrième alinéa.


**`DSP2-art-76#0`** — DSP2, article 76 — Remboursement d'opérations de paiement initiées par ou par l'intermédiaire du bénéficiaire

> 1. Les États membres veillent à ce qu'un payeur ait droit au remboursement par son prestataire de services de paiement d'une opération de paiement autorisée qui a été initiée par ou par l'intermédiaire du bénéficiaire et qui a déjà été exécutée, pour autant que les deux conditions suivantes soient remplies:
> a) l'autorisation n'indiquait pas le montant exact de l'opération de paiement lorsqu'elle a été donnée;
> b) le montant de l'opération de paiement dépassait le montant auquel le payeur pouvait raisonnablement s'attendre en tenant compte du profil de ses dépenses passées, des conditions prévues par son contrat-cadre et des circonstances pertinentes dans ce cas.
> À la demande du prestataire de services de paiement, le payeur a la charge de prouver que ces conditions sont remplies.
> Le remboursement correspond au montant total de l'opération de paiement exécutée. La date de valeur à laquelle le compte de paiement du payeur est crédité n'est pas postérieure à la date à laquelle il a été débité.
> Sans préjudice du paragraphe 3, les États membres veillent à ce que, outre le droit visé au présent paragraphe, en cas de prélèvements visés à l'article 1er du règlement (UE) n° 260/2012, le payeur jouisse d'un droit au remboursement inconditionnel dans les délais fixés à l'article 77 de la présente directive.
> 2. Aux fins du paragraphe 1, premier alinéa, point b), le payeur ne peut toutefois invoquer des raisons liées à une opération de change si le taux de change de référence convenu avec son prestataire de services de paiement conformément à l'article 45, paragraphe 1, point d), et à l'article 52, point 3) b), a été appliqué.
> 3. Il peut être convenu, dans un contrat-cadre entre le payeur et le prestataire de services de paiement, que le payeur n'a pas droit à un remboursement lorsque:
> a) le payeur a donné son consentement à l'exécution de l'opération de paiement directement au prestataire de services de paiement; et
> b) le cas échéant, les informations relatives à la future opération de paiement ont été fournies au payeur ou mises à sa disposition de la manière convenue, quatre semaines au moins avant l'échéance, par le prestataire de services de paiement ou par le bénéficiaire.
> 4. Pour les prélèvements dans des devises autres que l'euro, les États membres peuvent exiger de leurs prestataires de services de paiement qu'ils offrent des droits au remboursement plus favorables conformément à leurs schémas de prélèvement, à condition qu'ils soient plus avantageux pour le payeur.


### Leurres surveillés (decoys)


**`DSP2-art-71#0`** — DSP2, article 71 — Notification et correction des opérations de paiement non autorisées ou mal exécutées

> 1. L'utilisateur de services de paiement n'obtient du prestataire de services de paiement la correction d'une opération de paiement non autorisée ou mal exécutée que si l'utilisateur de services de paiement en informe sans retard injustifié le prestataire de services de paiement au moment où il constate une telle opération donnant lieu à une réclamation, y compris au titre de l'article 89, et au plus tard dans un délai de treize mois suivant la date de débit.
> Les délais de notification fixés au premier alinéa ne s'appliquent pas lorsque le prestataire de services de paiement n'a pas fourni ou mis à disposition les informations relatives à cette opération de paiement conformément au titre III.
> 2. Lorsqu'un prestataire de services d'initiation de paiement intervient, l'utilisateur de services de paiement obtient la correction par le prestataire de services de paiement gestionnaire du compte dans les conditions prévues au paragraphe 1 du présent article, sans préjudice de l'article 73, paragraphe 2, et de l'article 89, paragraphe 1.


**`DSP2-art-80#0`** — DSP2, article 80 — Irrévocabilité d'un ordre de paiement

> 1. Les États membres veillent à ce que l'utilisateur de services de paiement ne révoque pas un ordre de paiement une fois que celui-ci a été reçu par le prestataire de services de paiement du payeur, sauf disposition contraire du présent article.
> 2. Lorsque l'opération de paiement est initiée par un prestataire de services d'initiation de paiement ou par le bénéficiaire ou par son intermédiaire, le payeur ne révoque pas l'ordre de paiement après avoir donné son consentement à ce que le prestataire de services d'initiation de paiement initie l'opération de paiement ou après avoir donné son consentement à l'exécution de l'opération de paiement en faveur du bénéficiaire.
> 3. Toutefois, en cas de prélèvement et sans préjudice du droit au remboursement, le payeur peut révoquer l'ordre de paiement au plus tard à la fin du jour ouvrable précédant le jour convenu pour le débit des fonds.
> 4. Dans le cas visé à l'article 78, paragraphe 2, l'utilisateur de services de paiement peut révoquer un ordre de paiement au plus tard à la fin du jour ouvrable précédant le jour convenu.
> 5. Après expiration des délais fixés aux paragraphes 1 à 4, l'ordre de paiement ne peut être révoqué que si l'utilisateur de services de paiement et les prestataires de services de paiement concernés en sont convenus ainsi. Dans les cas visés aux paragraphes 2 et 3, le consentement du bénéficiaire est également requis. Si le contrat-cadre le prévoit, le prestataire de services de paiement concerné peut imputer des frais pour la révocation.


---

## q18-year-old-unauthorised-debit (hard)

**Question :** Je découvre sur mes relevés un débit que je n'ai jamais autorisé et qui date d'il y a un an : est-ce trop tard pour le contester ?

**Note de l'auteur :** Article 71: notification within thirteen months of the debit date — one year is still inside the window, so the correct answer is 'no, not too late'. Audit nuances applied: thirteen months is the ceiling, the user must still notify 'sans retard injustifié' once aware; and 'débit'/'autorisé' do overlap with the article, the earlier 'no shared vocabulary' claim was overstated. Decoy 77 (eight weeks) would produce the wrong 'too late' if retrieved instead.


### Passages attendus (expected)


**`DSP2-art-71#0`** — DSP2, article 71 — Notification et correction des opérations de paiement non autorisées ou mal exécutées

> 1. L'utilisateur de services de paiement n'obtient du prestataire de services de paiement la correction d'une opération de paiement non autorisée ou mal exécutée que si l'utilisateur de services de paiement en informe sans retard injustifié le prestataire de services de paiement au moment où il constate une telle opération donnant lieu à une réclamation, y compris au titre de l'article 89, et au plus tard dans un délai de treize mois suivant la date de débit.
> Les délais de notification fixés au premier alinéa ne s'appliquent pas lorsque le prestataire de services de paiement n'a pas fourni ou mis à disposition les informations relatives à cette opération de paiement conformément au titre III.
> 2. Lorsqu'un prestataire de services d'initiation de paiement intervient, l'utilisateur de services de paiement obtient la correction par le prestataire de services de paiement gestionnaire du compte dans les conditions prévues au paragraphe 1 du présent article, sans préjudice de l'article 73, paragraphe 2, et de l'article 89, paragraphe 1.


### Leurres surveillés (decoys)


**`DSP2-art-77#0`** — DSP2, article 77 — Demandes de remboursement d'opérations de paiement initiées par ou par l'intermédiaire du bénéficiaire

> 1. Les États membres veillent à ce que le payeur puisse demander le remboursement, visé à l'article 76, d'une opération de paiement autorisée initiée par ou par l'intermédiaire du bénéficiaire pendant une période de huit semaines à compter de la date à laquelle les fonds ont été débités.
> 2. Dans un délai de dix jours ouvrables suivant la réception de la demande de remboursement, le prestataire de services de paiement soit rembourse le montant total de l'opération de paiement, soit justifie son refus de remboursement, en indiquant les organismes que le payeur peut alors saisir conformément aux articles 99 à 102 si le payeur n'accepte pas les raisons données.
> Le droit du prestataire de services de paiement, au titre du premier alinéa du présent paragraphe, de refuser le remboursement ne s'applique pas dans le cas visé à l'article 76, paragraphe 1, quatrième alinéa.


**`DSP2-art-74#0`** — DSP2, article 74 — Responsabilité du payeur en cas d'opérations de paiement non autorisées

> 1. Par dérogation à l'article 73, le payeur peut être tenu de supporter, jusqu'à concurrence de 50 EUR, les pertes liées à toute opération de paiement non autorisée consécutive à l'utilisation d'un instrument de paiement perdu ou volé ou au détournement d'un instrument de paiement.
> Le premier alinéa ne s'applique pas si:
> a) la perte, le vol ou le détournement d'un instrument de paiement ne pouvait être détecté par le payeur avant le paiement, sauf si le payeur a agi frauduleusement; ou
> b) la perte est due à des actes ou à une carence d'un salarié, d'un agent ou d'une succursale d'un prestataire de services de paiement ou d'une entité vers laquelle ses activités ont été externalisées.
> Le payeur supporte toutes les pertes occasionnées par des opérations de paiement non autorisées si ces pertes résultent d'un agissement frauduleux de la part du payeur ou du fait qu'il n'a pas satisfait, intentionnellement ou à la suite d'une négligence grave, à une ou à plusieurs des obligations qui lui incombent en vertu de l'article 69. Dans ce cas, le montant maximal visé au premier alinéa ne s'applique pas.
> Lorsque le payeur n'a pas agi de manière frauduleuse ni n'a manqué intentionnellement aux obligations qui lui incombent en vertu de l'article 69, les États membres peuvent limiter la responsabilité visée au présent paragraphe en tenant compte, notamment, de la nature des données de sécurité personnalisées et des circonstances particulières dans lesquelles l'instrument de paiement a été perdu, volé ou détourné.
> 2. Lorsque le prestataire de services de paiement du payeur n'exige pas une authentification forte du client, le payeur ne supporte aucune perte financière éventuelle à moins qu'il ait agi frauduleusement. Lorsque le bénéficiaire ou son prestataire de services de paiement n'accepte pas une authentification forte du client, il rembourse le préjudice financier causé au prestataire de services de paiement du payeur.
> 3. Sauf agissement frauduleux de sa part, le payeur ne supporte aucune conséquence financière résultant de l'utilisation d'un instrument de paiement perdu, volé ou détourné, survenue après la notification prévue à l'article 69, paragraphe 1, point b).
> Si le prestataire de services de paiement ne fournit pas de moyens appropriés permettant, à tout moment, la notification de la perte, du vol ou du détournement d'un instrument de paiement, conformément à l'article 70, paragraphe 1, point c), le payeur n'est pas tenu, sauf agissement frauduleux de sa part, de supporter les conséquences financières résultant de l'utilisation de cet instrument de paiement.


---

## q19-transfer-execution-time (easy)

**Question :** Quel est le délai maximal pour qu'un virement soit crédité au prestataire du bénéficiaire ?

**Note de l'auteur :** Article 83(1): end of the next business day after receipt, plus one more day for paper-initiated orders. Audit nuance applied: article 82(2) lets the parties agree a longer deadline (max four business days intra-Union) for operations outside 82(1) — a complete answer may scope the D+1 rule to euro/intra-EEA-currency operations, and citing 82 must not be penalised. The decoys are the neighbouring steps of the same timeline: 78 fixes the moment of receipt, 87 the value date.


### Passages attendus (expected)


**`DSP2-art-83#0`** — DSP2, article 83 — Opérations de paiement effectuées vers un compte de paiement

> 1. Les États membres exigent du prestataire de services de paiement du payeur qu'il veille à ce que, après la réception visée à l'article 78, le montant de l'opération de paiement soit crédité sur le compte du prestataire de services de paiement du bénéficiaire au plus tard à la fin du premier jour ouvrable suivant. Ce délai peut être prolongé d'un jour ouvrable supplémentaire dans le cas des opérations de paiement initiées sur support papier.
> 2. Les États membres exigent du prestataire de services de paiement du bénéficiaire qu'après avoir reçu les fonds, il attribue une date de valeur à l'opération de paiement et en mette le montant à disposition sur le compte de paiement du bénéficiaire conformément à l'article 87.
> 3. Les États membres exigent du prestataire de services de paiement du bénéficiaire qu'il transmette un ordre de paiement initié par ou par l'intermédiaire du bénéficiaire au prestataire de services de paiement du payeur dans les délais convenus entre le bénéficiaire et le prestataire de services de paiement, de manière à permettre le règlement à la date convenue en cas de prélèvement.


### Références tolérées (acceptable)


**`DSP2-art-82#0`** — DSP2, article 82 — Champ d'application

> 1. La présente section s'applique:
> a) aux opérations de paiement effectuées en euros;
> b) aux opérations de paiement nationales effectuées dans la devise d'un État membre n'appartenant pas à la zone euro;
> c) aux opérations de paiement entraînant une seule conversion entre l'euro et la devise d'un État membre n'appartenant pas à la zone euro, à condition que la conversion requise soit effectuée dans l'État membre n'appartenant pas à la zone euro concerné et que, en cas d'opérations de paiement transfrontalières, le transfert transfrontalier s'effectue en euros.
> 2. La présente section s'applique aux opérations de paiement non visées au paragraphe 1, à moins que l'utilisateur de services de paiement et le prestataire de services de paiement en soient convenus autrement, à l'exception de l'article 87, auquel les parties ne peuvent déroger. Cependant, si l'utilisateur de services de paiement et le prestataire de services de paiement conviennent d'un délai plus long que celui fixé à l'article 83 pour des opérations de paiement à l'intérieur de l'Union, ce délai plus long ne peut pas dépasser quatre jours ouvrables à compter de la réception visée à l'article 78.


### Leurres surveillés (decoys)


**`DSP2-art-87#0`** — DSP2, article 87 — Date de valeur et disponibilité des fonds

> 1. Les États membres veillent à ce que, pour le compte de paiement du bénéficiaire, la date de valeur du crédit ne soit pas postérieure à celle du jour ouvrable au cours duquel le montant de l'opération de paiement est crédité sur le compte du prestataire de services de paiement du bénéficiaire.
> 2. Le prestataire de services de paiement du bénéficiaire veille à ce que le montant de l'opération de paiement soit à la disposition du bénéficiaire immédiatement après que ce montant a été crédité sur le compte du prestataire de services de paiement du bénéficiaire lorsque, pour sa part:
> a) il n'y a pas de conversion; ou
> b) il y a conversion entre l'euro et la devise d'un État membre ou entre les devises de deux États membres.
> L'obligation énoncée au présent paragraphe vaut également pour les opérations de paiement qui se déroulent au sein d'un seul et même prestataire de services de paiement
> 3. Les États membres veillent à ce que, pour le compte de paiement du payeur, la date de valeur du débit ne soit pas antérieure au moment où le montant de l'opération de paiement est débité de ce compte de paiement.


**`DSP2-art-78#0`** — DSP2, article 78 — Réception des ordres de paiement

> 1. Les États membres veillent à ce que le moment de réception soit le moment où l'ordre de paiement est reçu par le prestataire de services de paiement du payeur.
> Le compte du payeur n'est pas débité avant réception de l'ordre de paiement. Si le moment de réception n'est pas un jour ouvrable pour le prestataire de services de paiement du payeur, l'ordre de paiement est réputé avoir été reçu le jour ouvrable suivant. Le prestataire de services de paiement peut établir une heure limite proche de la fin d'un jour ouvrable au-delà de laquelle tout ordre de paiement reçu est réputé avoir été reçu le jour ouvrable suivant.
> 2. Si l'utilisateur de services de paiement qui initie l'ordre de paiement et le prestataire de services de paiement conviennent que l'exécution de l'ordre de paiement commencera un jour donné, ou à l'issue d'une période déterminée, ou le jour où le payeur a mis les fonds à la disposition du prestataire de services de paiement, le moment de réception aux fins de l'article 83 est réputé être le jour convenu. Si le jour convenu n'est pas un jour ouvrable pour le prestataire de services de paiement, l'ordre de paiement est réputé avoir été reçu le jour ouvrable suivant.


---

## q20-burden-of-proof (medium)

**Question :** Je conteste un paiement que je n'ai jamais fait : est-ce à moi de prouver que ce n'est pas moi, ou à la banque ?

**Note de l'auteur :** Article 72: the burden is on the provider, and recorded use of the instrument 'ne suffit pas nécessairement' in itself as proof (audit nuance: the article hedges with 'nécessairement', keep the hedge in the judged answer). Decoy 41 is also a burden-of-proof article — but about information requirements. Register-identical, subject-different.


### Passages attendus (expected)


**`DSP2-art-72#0`** — DSP2, article 72 — Preuve de l'authentification et de l'exécution des opérations de paiement

> 1. Les États membres exigent que, lorsqu'un utilisateur de services de paiement nie avoir autorisé une opération de paiement qui a été exécutée ou affirme que l'opération de paiement n'a pas été exécutée correctement, il incombe au prestataire de services de paiement de prouver que l'opération en question a été authentifiée, dûment enregistrée et comptabilisée et qu'elle n'a pas été affectée par une déficience technique ou autre du service fourni par le prestataire de services de paiement.
> Si l'opération de paiement est initiée par l'intermédiaire d'un prestataire de services d'initiation de paiement, c'est à ce dernier qu'incombe la charge de prouver que, pour ce qui le concerne, l'opération en question a été authentifiée et dûment enregistrée et qu'elle n'a pas été affectée par une déficience technique ou autre en relation avec le service de paiement qu'il doit assurer.
> 2. Lorsqu'un utilisateur de services de paiement nie avoir autorisé une opération de paiement qui a été exécutée, l'utilisation d'un instrument de paiement, telle qu'enregistrée par le prestataire de services de paiement, y compris le prestataire de services d'initiation de paiement le cas échéant, ne suffit pas nécessairement en tant que telle à prouver que l'opération de paiement a été autorisée par le payeur ou que celui-ci a agi frauduleusement ou n'a pas satisfait, intentionnellement ou à la suite d'une négligence grave, à une ou à plusieurs des obligations qui lui incombent en vertu de l'article 69. Le prestataire de services de paiement, y compris, le cas échéant, le prestataire de services d'initiation de paiement, fournit des éléments afin de prouver la fraude ou la négligence grave commise par l'utilisateur de services de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-41#0`** — DSP2, article 41 — Charge de la preuve s'agissant des exigences en matière d'information

> Les États membres disposent qu'il incombe au prestataire de services de paiement de prouver qu'il a satisfait aux exigences en matière d'information fixées dans le présent titre.


**`DSP2-art-73#0`** — DSP2, article 73 — Responsabilité du prestataire de services de paiement en cas d'opérations de paiement non autorisées

> 1. Les États membres veillent, sans préjudice de l'article 71, à ce que, en cas d'opération de paiement non autorisée, le prestataire de services de paiement du payeur rembourse au payeur le montant de cette opération immédiatement après avoir pris connaissance de l'opération ou après en avoir été informé, et en tout état de cause au plus tard à la fin du premier jour ouvrable suivant, sauf si le prestataire de services de paiement du payeur a de bonnes raisons de soupçonner une fraude et s'il communique ces raisons par écrit à l'autorité nationale concernée. Le cas échéant, le prestataire de services de paiement du payeur rétablit le compte de paiement débité dans l'état où il se serait trouvé si l'opération de paiement non autorisée n'avait pas eu lieu. Cela suppose par ailleurs que la date de valeur à laquelle le compte de paiement du payeur est crédité n'est pas postérieure à la date à laquelle il avait été débité.
> 2. Lorsque l'opération de paiement est initiée par l'intermédiaire d'un prestataire de services d'initiation de paiement, le prestataire de services de paiement gestionnaire du compte rembourse immédiatement, et en tout état de cause au plus tard à la fin du premier jour ouvrable suivant, le montant de l'opération de paiement non autorisée et, le cas échéant, rétablit le compte de paiement débité dans l'état où il se serait trouvé si l'opération de paiement non autorisée n'avait pas eu lieu.
> Si le prestataire de services d'initiation de paiement est responsable de l'opération de paiement non autorisée, il indemnise immédiatement le prestataire de services de paiement gestionnaire du compte, à sa demande, pour les pertes subies ou les sommes payées en raison du remboursement du payeur, y compris le montant de l'opération de paiement non autorisée. Conformément à l'article 72, paragraphe 1, c'est au prestataire de services d'initiation de paiement qu'incombe la charge de prouver que, pour ce qui le concerne, l'opération en question a été authentifiée et dûment enregistrée et qu'elle n'a pas été affectée par une déficience technique ou autre en relation avec le service de paiement qu'il doit assurer.
> 3. Une indemnisation financière complémentaire peut être déterminée conformément à la loi applicable au contrat conclu entre le payeur et le prestataire de services de paiement ou, le cas échéant, au contrat conclu entre le payeur et le prestataire de services d'initiation de paiement.


---

## q21-wrong-iban (hard)

**Question :** J'ai fait un virement avec un mauvais IBAN et l'argent est parti chez un inconnu, la banque doit-elle me rembourser ?

**Note de l'auteur :** 'IBAN' appears nowhere in the corpus; article 88 says 'identifiant unique'. Counter-intuitive answer: the provider is NOT liable, but must make reasonable efforts to recover the funds. Decoy 89 (liability for defective execution) is the near-miss that would flip the answer — and 89 expressly reserves article 88, which validates the decoy choice. Audited OK.


### Passages attendus (expected)


**`DSP2-art-88#0`** — DSP2, article 88 — Identifiants uniques inexacts

> 1. Un ordre de paiement exécuté conformément à l'identifiant unique est réputé être correctement exécuté pour ce qui concerne le bénéficiaire indiqué par l'identifiant unique.
> 2. Si l'identifiant unique fourni par l'utilisateur de services de paiement est inexact, le prestataire de services de paiement n'est pas responsable au titre de l'article 89 de la non-exécution ou de la mauvaise exécution de l'opération de paiement.
> 3. Toutefois, le prestataire de services de paiement du payeur s'efforce, dans la mesure du raisonnable, de récupérer les fonds engagés dans l'opération de paiement. Le prestataire de services de paiement du bénéficiaire coopère à ces efforts également en communiquant au prestataire de services de paiement du payeur toutes les informations utiles pour récupérer les fonds.
> Au cas où il n'est pas possible de récupérer les fonds comme prévu au premier alinéa, le prestataire de services de paiement du payeur fournit au payeur, sur demande écrite, toutes les informations dont il dispose et qui présentent un intérêt pour le payeur afin que celui-ci puisse introduire un recours devant une juridiction pour récupérer les fonds.
> 4. Si le contrat-cadre le prévoit, le prestataire de services de paiement peut imputer des frais de recouvrement à l'utilisateur de services de paiement.
> 5. Si l'utilisateur de services de paiement fournit des informations en sus de celles prévues à l'article 45, paragraphe 1, point a), ou à l'article 52, point 2) b), le prestataire de services de paiement n'est responsable que de l'exécution de l'opération de paiement conformément à l'identifiant unique fourni par l'utilisateur de services de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-89#0`** — DSP2, article 89 — Responsabilité des prestataires de services de paiement en cas de non-exécution, de mauvaise exécution ou d'exécution tardive d'opérations de paiement

> 1. Lorsqu'un ordre de paiement est directement initié par le payeur, le prestataire de services de paiement du payeur est, sans préjudice de l'article 71, de l'article 88, paragraphes 2 et 3, et de l'article 93, responsable de la bonne exécution de l'opération de paiement à l'égard du payeur, à moins qu'il ne puisse démontrer au payeur et, le cas échéant, au prestataire de services de paiement du bénéficiaire que le prestataire de services de paiement du bénéficiaire a reçu le montant de l'opération de paiement conformément à l'article 83, paragraphe 1. Dans ce cas, c'est le prestataire de services de paiement du bénéficiaire qui est responsable de la bonne exécution de l'opération de paiement à l'égard du bénéficiaire.
> Lorsque le prestataire de services de paiement du payeur est responsable au titre du premier alinéa, il restitue sans tarder au payeur le montant de l'opération de paiement non exécutée ou mal exécutée et, si besoin est, rétablit le compte de paiement débité dans la situation qui aurait prévalu si la mauvaise opération de paiement n'avait pas eu lieu.
> La date de valeur à laquelle le compte de paiement du payeur est crédité n'est pas postérieure à la date à laquelle il a été débité.
> Lorsque le prestataire de services de paiement du bénéficiaire est responsable au titre du premier alinéa, il met immédiatement le montant de l'opération de paiement à la disposition du bénéficiaire et, si besoin est, crédite le compte de paiement du bénéficiaire du montant correspondant.
> La date de valeur à laquelle le compte de paiement du bénéficiaire a été crédité n'est pas postérieure à la date de valeur qui lui aurait été attribuée si l'opération avait été correctement exécutée, conformément à l'article 87.
> Lorsqu'une opération de paiement est exécutée tardivement, le prestataire de services de paiement du bénéficiaire veille, à la demande du prestataire de services de paiement du payeur agissant pour le compte du payeur, à ce que la date de valeur à laquelle le compte de paiement du bénéficiaire a été crédité ne soit pas postérieure à la date de valeur qui lui aurait été attribuée si l'opération avait été correctement exécutée.
> Dans le cas d'une opération de paiement non exécutée ou mal exécutée pour laquelle l'ordre de paiement est initié par le payeur, le prestataire de services de paiement du payeur s'efforce immédiatement, sur demande, quelle que soit la responsabilité déterminée au titre du présent paragraphe, de retrouver la trace de l'opération de paiement et notifie le résultat de sa recherche au payeur, sans frais pour celui-ci.


**`DSP2-art-93#0`** — DSP2, article 93 — Circonstances anormales et imprévisibles

> Aucune responsabilité au titre des chapitres 2 ou 3 n'est engagée en cas de circonstances anormales et imprévisibles échappant au contrôle de la partie qui fait valoir ces circonstances, dont les suites auraient été inévitables malgré tous les efforts déployés, ni lorsque le prestataire de services de paiement est lié par d'autres obligations juridiques prévues par le droit de l'Union ou le droit national.


---

## q22-card-blocked-by-bank (medium)

**Question :** Ma banque a bloqué ma carte sans me demander mon avis, en avait-elle le droit et que doit-elle faire maintenant ?

**Note de l'auteur :** Article 68(2-4), audit nuances applied: blocking requires that the FRAMEWORK CONTRACT provides for it, for objectively motivated reasons — instrument security, presumed unauthorised or fraudulent use, or sharply increased credit risk on a credit line; the payer must be informed if possible before and at the latest immediately after, and the instrument unblocked or replaced once the reasons are gone. Article 70(1)(c) (means to request unblocking at any time) is acceptable. Decoys: 69 (user-side duties) and 79 (refusal of a payment order — an adjacent 'the bank blocked my payment' register).


### Passages attendus (expected)


**`DSP2-art-68#0`** — DSP2, article 68 — Limitation de l'utilisation des instruments de paiement et de l'accès des prestataires de services de paiement aux comptes de paiement

> 1. Lorsqu'un instrument de paiement spécifique est utilisé aux fins de donner le consentement, le payeur et le prestataire de services de paiement peuvent convenir de limites de dépenses pour les opérations de paiement exécutées au moyen dudit instrument de paiement.
> 2. Si le contrat-cadre le prévoit, le prestataire de services de paiement peut se réserver le droit de bloquer l'instrument de paiement, pour des raisons objectivement motivées ayant trait à la sécurité de l'instrument de paiement, à une présomption d'utilisation non autorisée ou frauduleuse de l'instrument de paiement ou, s'il s'agit d'un instrument de paiement doté d'une ligne de crédit, au risque sensiblement accru que le payeur soit dans l'incapacité de s'acquitter de son obligation de paiement.
> 3. Dans ces cas, le prestataire de services de paiement informe le payeur, de la manière convenue, du blocage de l'instrument de paiement et des raisons de ce blocage, si possible avant que l'instrument de paiement ne soit bloqué et au plus tard immédiatement après, à moins que le fait de fournir cette information ne soit pas acceptable pour des raisons de sécurité objectivement justifiées ou soit interdit en vertu d'une autre disposition du droit de l'Union ou de droit national pertinente.
> 4. Le prestataire de services de paiement débloque l'instrument de paiement ou remplace celui-ci par un nouvel instrument de paiement dès lors que les raisons justifiant le blocage n'existent plus.
> 5. Un prestataire de services de paiement gestionnaire du compte peut refuser à un prestataire de services d'information sur les comptes ou à un prestataire de services d'initiation de paiement l'accès à un compte de paiement pour des raisons objectivement motivées et documentées liées à un accès non autorisé ou frauduleux au compte de paiement de la part dudit prestataire de services d'information sur les comptes ou dudit prestataire de services d'initiation de paiement, y compris l'initiation non autorisée ou frauduleuse d'une opération de paiement. Dans ces cas, le prestataire de services de paiement gestionnaire du compte informe le payeur, de la manière convenue, du refus d'accès au compte de paiement et des raisons de ce refus. Cette information est, si possible, donnée au payeur avant que l'accès ne soit refusé et au plus tard immédiatement après ce refus, à moins que le fait de fournir cette information ne soit pas acceptable pour des raisons de sécurité objectivement justifiées ou soit interdit en vertu d'une autre disposition du droit de l'Union ou de droit national pertinente.
> Le prestataire de services de paiement gestionnaire du compte permet l'accès au compte de paiement dès lors que les raisons justifiant le refus n'existent plus.


### Références tolérées (acceptable)


**`DSP2-art-70#0`** — DSP2, article 70 — Obligations du prestataire de services de paiement liées aux instruments de paiement

> 1. Le prestataire de services de paiement qui émet un instrument de paiement:
> a) s'assure que les données de sécurité personnalisées ne sont pas accessibles à d'autres parties que l'utilisateur de services de paiement qui est autorisé à utiliser cet instrument, sans préjudice des obligations de l'utilisateur de services de paiement énoncées à l'article 69;
> b) s'abstient d'envoyer tout instrument de paiement non sollicité, sauf dans le cas où un instrument de paiement déjà donné à l'utilisateur de services de paiement doit être remplacé;
> c) veille à la disponibilité, à tout moment, de moyens appropriés permettant à l'utilisateur de services de paiement de procéder à la notification prévue à l'article 69, paragraphe 1, point b), ou de demander le déblocage de l'instrument de paiement conformément à l'article 68, paragraphe 4; le prestataire de services de paiement fournit sur demande à l'utilisateur de services de paiement, pendant dix-huit mois à compter de la notification, les moyens de prouver que ce dernier a bien procédé à cette notification;
> d) fournit à l'utilisateur de services de paiement la possibilité de procéder à la notification prévue à l'article 69, paragraphe 1, point b), à titre gratuit et ne facture, éventuellement, que les coûts de remplacement directement imputables à cet instrument de paiement;
> e) empêche toute utilisation de l'instrument de paiement après une notification effectuée en application de l'article 69, paragraphe 1, point b).
> 2. Le prestataire de services de paiement supporte le risque lié à l'envoi à l'utilisateur de services de paiement d'un instrument de paiement ou de toute donnée de sécurité personnalisée relative à celui-ci.


### Leurres surveillés (decoys)


**`DSP2-art-69#0`** — DSP2, article 69 — Obligations de l'utilisateur de services de paiement liées aux instruments de paiement et aux données de sécurité personnalisées

> 1. L'utilisateur de services de paiement habilité à utiliser un instrument de paiement:
> a) utilise l'instrument de paiement conformément aux conditions régissant l'émission et l'utilisation de cet instrument de paiement, qui doivent être objectives, non discriminatoires et proportionnées;
> b) lorsqu'il a connaissance de la perte, du vol, du détournement ou de toute utilisation non autorisée de l'instrument de paiement, il en informe sans tarder son prestataire de services de paiement ou l'entité désignée par celui-ci.
> 2. Aux fins du paragraphe 1, point a), dès qu'il reçoit un instrument de paiement, l'utilisateur de services de paiement prend, en particulier, toute mesure raisonnable pour préserver la sécurité de ses données de sécurité personnalisées.


**`DSP2-art-79#0`** — DSP2, article 79 — Refus d'un ordre de paiement

> 1. Lorsque le prestataire de services de paiement refuse d'exécuter un ordre de paiement ou d'initier une opération de paiement, le refus et, si possible, les motifs de ce refus ainsi que la procédure à suivre pour corriger toute erreur factuelle l'ayant entraîné sont notifiés à l'utilisateur de services de paiement, à moins d'une interdiction en vertu d'une autre disposition du droit de l'Union ou de droit national pertinente.
> Le prestataire de services de paiement fournit la notification ou la met à disposition selon les modalités convenues, dès que possible et, en tout cas, dans les délais prévus à l'article 83.
> Le contrat-cadre peut prévoir la possibilité pour le prestataire de services de paiement d'imputer des frais raisonnables pour un tel refus si celui-ci est objectivement justifié.
> 2. Lorsque toutes les conditions énoncées dans le contrat-cadre du payeur sont réunies, le prestataire de services de paiement du payeur ne refuse pas d'exécuter un ordre de paiement autorisé, que l'ordre de paiement soit initié par un payeur, y compris par un prestataire de services d'initiation de paiement, ou par ou par l'intermédiaire d'un bénéficiaire, à moins d'une interdiction en vertu d'une autre disposition du droit de l'Union ou de droit national pertinente.
> 3. Aux fins des articles 83 et 89, un ordre de paiement dont l'exécution a été refusée est réputé non reçu.


---

## q23-major-incident-notification (medium)

**Question :** Après un incident de sécurité majeur, qui un prestataire de services de paiement doit-il prévenir, et quand ?

**Note de l'auteur :** Article 96(1): the home competent authority without undue delay, plus the users when their financial interests are or may be affected. Decoy 95 is the sibling (risk management framework, annual assessment); decoy 5 mentions incident procedures but inside the authorisation application. Audited OK.


### Passages attendus (expected)


**`DSP2-art-96#0`** — DSP2, article 96 — Notification des incidents

> 1. En cas d'incident opérationnel ou de sécurité majeur, les prestataires de services de paiement informent sans retard injustifié l'autorité compétente dans l'État membre d'origine du prestataire de services de paiement.
> Lorsque l'incident a ou est susceptible d'avoir des répercussions sur les intérêts financiers de ses utilisateurs de services de paiement, le prestataire de services de paiement informe sans retard injustifié ses utilisateurs de services de paiement de l'incident et de toutes les mesures disponibles qu'ils peuvent prendre pour atténuer les effets dommageables de l'incident.
> 2. Dès réception de la notification visée au paragraphe 1, l'autorité compétente de l'État membre d'origine communique sans retard injustifié les détails importants de l'incident à l'ABE et à la BCE, et, après avoir évalué la pertinence de l'incident pour d'autres autorités concernées de cet État membre, informe celles-ci en conséquence.
> L'ABE et la BCE, en coopération avec l'autorité compétente de l'État membre d'origine, évaluent la pertinence de l'incident pour d'autres autorités concernées au niveau national et de l'Union et informent celles-ci en conséquence. La BCE informe les membres du SEBC des questions pertinentes pour le système de paiement.
> Sur la base de cette notification, les autorités compétentes prennent, le cas échéant, toutes les mesures nécessaires afin de protéger la sécurité immédiate du système financier.
> 3. D'ici au 13 janvier 2018, l'ABE, en étroite coopération avec la BCE et après avoir consulté toutes les parties concernées, y compris sur le marché des services de paiement, représentant tous les intérêts en présence, émet des orientations conformément à l'article 16 du règlement (UE) n° 1093/2010 à l'intention des destinataires suivants:
> a) des prestataires de service de paiement, concernant la classification des incidents majeurs visés au paragraphe 1 et le contenu, le format, y compris des modèles de notification, et les procédures pour la notification de ces incidents;
> b) des autorités compétentes, concernant les critères permettant d'évaluer la pertinence de l'incident et les éléments des notifications d'incident à communiquer à d'autres autorités nationales.
> 4. L'ABE, en étroite coopération avec la BCE, réexamine les orientations visées au paragraphe 3 à intervalles réguliers et, en tout état de cause, au moins tous les deux ans.
> 5. Lorsqu'elle émet et réexamine les orientations visées au paragraphe 3, l'ABE tient compte des normes et/ou des spécifications mises au point et publiées par l'Agence de l'Union européenne chargée de la sécurité des réseaux et de l'information pour des secteurs exerçant des activités autres que la fourniture de services de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-95#0`** — DSP2, article 95 — Gestion des risques opérationnels et de sécurité

> 1. Les États membres veillent à ce que les prestataires de services de paiement établissent un cadre prévoyant des mesures d'atténuation et des mécanismes de contrôle appropriés en vue de gérer les risques opérationnels et de sécurité, liés aux services de paiement qu'ils fournissent. Ce cadre prévoit que les prestataires de services de paiement établissent et maintiennent des procédures efficaces de gestion des incidents, y compris pour la détection et la classification des incidents opérationnels et de sécurité majeurs.
> 2. Les États membres veillent à ce que les prestataires de services de paiement fournissent à l'autorité compétente, chaque année ou à des intervalles plus rapprochés fixés par l'autorité compétente, une évaluation à jour et exhaustive des risques opérationnels et de sécurité liés aux services de paiement qu'ils fournissent et des informations sur le caractère adéquat des mesures d'atténuation et des mécanismes de contrôle mis en œuvre pour faire face à ces risques.
> 3. D'ici au 13 juillet 2017, l'ABE, en étroite coopération avec la BCE et après avoir consulté toutes les parties concernées, y compris sur le marché des services de paiement, représentant tous les intérêts en présence, émet des orientations conformément à l'article 16 du règlement (UE) n° 1093/2010 concernant l'établissement, la mise en œuvre et le suivi des mesures de sécurité, y compris, le cas échéant, des procédures de certification.
> L'ABE, en étroite coopération avec la BCE, réexamine à intervalles réguliers les orientations visées au premier alinéa et, en tout état de cause, au moins tous les deux ans.
> 4. Tenant compte de l'expérience acquise dans l'application des orientations visées au paragraphe 3, l'ABE, le cas échéant à la demande de la Commission, élabore des projets de normes techniques de réglementation concernant les critères et les conditions pour l'établissement et le suivi des mesures de sécurité.
> La Commission est habilitée à adopter les normes techniques de réglementation visées au premier alinéa, conformément aux articles 10 à 14 du règlement (UE) n° 1093/2010.
> 5. L'ABE encourage la coopération, y compris l'échange d'informations, dans le domaine des risques opérationnels et de sécurité associés aux services de paiement entre les autorités compétentes, et entre les autorités compétentes et la BCE et, le cas échéant, l'Agence de l'Union européenne chargée de la sécurité des réseaux et de l'information.


**`DSP2-art-5#0`** — DSP2, article 5 — Demandes d'agrément

> 1. L'obtention de l'agrément en tant qu'établissement de paiement est subordonnée à la soumission, aux autorités compétentes de l'État membre d'origine, d'une demande accompagnée des informations suivantes:
> a) un programme d'activité indiquant, en particulier, le type de services de paiement envisagé;
> b) un plan d'affaires contenant notamment un calcul budgétaire prévisionnel afférent aux trois premiers exercices, qui démontre que le demandeur est en mesure de mettre en œuvre les systèmes, ressources et procédures appropriés et proportionnés nécessaires à son bon fonctionnement;
> c) la preuve que l'établissement de paiement dispose du capital initial prévu à l'article 7;
> d) pour les établissements de paiement visés à l'article 10, paragraphe 1, une description des mesures prises pour protéger les fonds des utilisateurs de services de paiement conformément à l'article 10;
> e) une description du dispositif de gouvernance d'entreprise et des mécanismes de contrôle interne, notamment des procédures administratives, de gestion des risques et comptables du demandeur, qui démontre que ce dispositif de gouvernance d'entreprise, ces mécanismes de contrôle et ces procédures sont proportionnés, adaptés, sains et adéquats;
> f) une description de la procédure en place pour assurer la surveillance, le traitement et le suivi des incidents de sécurité et des réclamations de clients liées à la sécurité, y compris un mécanisme de signalement des incidents qui tient compte des obligations de notification incombant à l'établissement de paiement en vertu de l'article 96;
> g) une description du processus en place pour enregistrer, surveiller et restreindre l'accès aux données de paiement sensibles et garder la trace de ces accès;
> h) une description des dispositions en matière de continuité des activités, y compris une désignation claire des activités essentielles, des plans d'urgence appropriés et une procédure prévoyant de soumettre ces plans à des tests et de réexaminer périodiquement leur adéquation et leur efficience;
> i) une description des principes et des définitions appliqués pour la collecte de données statistiques relatives aux performances, aux opérations et à la fraude;
> j) un document relatif à la politique de sécurité, comprenant une analyse détaillée des risques en ce qui concerne les services de paiement proposés et une description des mesures de maîtrise et d'atténuation prises pour protéger les utilisateurs de services de paiement de façon adéquate contre les risques décelés en matière de sécurité, y compris la fraude et l'utilisation illicite de données sensibles ou à caractère personnel;


---

## q24-pisp-credentials-storage (hard)

**Question :** Le service qui initie mes virements depuis mon compte bancaire peut-il stocker mon mot de passe bancaire ?

**Note de l'auteur :** Article 66(3)(b) suffices for the 'non': the personalised security credentials must be accessible to NOBODY but the user and their issuer — a PISP storing the password makes them accessible to itself (the audit's 'tous requis' was rejected on this ground). The definitional chain is acceptable as a complement: 66(3)(e) bans storing 'données de paiement sensibles', which article 4 points 31-32 expand to include the credentials. Audit correction applied to the decoy rationale: RTS article 22 DOES bind PISPs (they are payment service providers); its trap is 22(2)(b) — 'pas conservés en texte clair' reads as if ENCRYPTED storage were permitted, when DSP2 66 forbids the PISP any storage at all.


### Passages attendus (expected)


**`DSP2-art-66#0`** — DSP2, article 66 — Règles relatives à l'accès au compte de paiement en cas de services d'initiation de paiement

> 1. Les États membres font en sorte qu'un payeur ait le droit de s'adresser à un prestataire de services d'initiation de paiement pour obtenir les services de paiement visés à l'annexe I, point 7. Ce droit ne s'applique pas lorsque le compte de paiement n'est pas accessible en ligne.
> 2. Lorsque le payeur donne son consentement explicite à l'exécution d'un paiement conformément à l'article 64, le prestataire de services de paiement gestionnaire du compte exécute les actions prévues au paragraphe 4 du présent article afin de garantir le droit du payeur de recourir à un service d'initiation de paiement.
> 3. Le prestataire de services d'initiation de paiement:
> a) ne détient à aucun moment les fonds du payeur en liaison avec la fourniture du service d'initiation de paiement;
> b) veille à ce que les données de sécurité personnalisées de l'utilisateur de services de paiement ne soient pas accessibles à d'autres parties que l'utilisateur et l'émetteur desdites données et veille à transmettre celles-ci au moyen de canaux sûrs et efficaces;
> c) veille à ce que toute autre information relative à l'utilisateur de services de paiement, obtenue lors de la fourniture de services d'initiation de paiement, ne soit communiquée qu'au bénéficiaire et uniquement avec le consentement explicite de l'utilisateur de services de paiement;
> d) chaque fois qu'un paiement est initié, s'identifie auprès du prestataire de services de paiement gestionnaire du compte du payeur et communique avec le prestataire de services de paiement gestionnaire du compte, le payeur et le bénéficiaire de manière sécurisée, conformément à l'article 98, paragraphe 1, point d);
> e) ne stocke pas de données de paiement sensibles concernant l'utilisateur de services de paiement;
> f) ne demande pas à l'utilisateur de services de paiement des données autres que celles nécessaires pour fournir le service d'initiation de paiement;
> g) n'utilise, ne consulte ou ne stocke des données à des fins autres que la fourniture du service d'initiation de paiement expressément demandée par le payeur;
> h) ne modifie pas le montant, le bénéficiaire ou tout autre caractéristique de l'opération.
> 4. Le prestataire de services de paiement gestionnaire du compte:
> a) communique de manière sécurisée avec les prestataires de services d'initiation de paiement, conformément à l'article 98, paragraphe 1, point d);
> b) immédiatement après avoir reçu l'ordre de paiement d'un prestataire de services d'initiation de paiement, fournit au prestataire de services d'initiation de paiement, ou met à sa disposition, toutes les informations sur l'initiation de l'opération de paiement et toutes les informations auxquelles il a lui-même accès concernant l'exécution de l'opération de paiement;


### Références tolérées (acceptable)


**`DSP2-art-4#2`** — DSP2, article 4 — Définitions

> Aux fins de la présente directive, on entend par:
> 26) «date de valeur», la date de référence utilisée par un prestataire de services de paiement pour calculer les intérêts applicables aux fonds débités d'un compte de paiement ou crédités sur un compte de paiement;
> 27) «taux de change de référence», le taux de change qui sert de base pour calculer les opérations de change et qui est mis à la disposition par le prestataire de services de paiement ou émane d'une source accessible au public;
> 28) «taux d'intérêt de référence», le taux d'intérêt servant de base pour calculer les intérêts à appliquer et qui provient d'une source accessible au public pouvant être vérifiée par les deux parties à un contrat de services de paiement;
> 29) «authentification», une procédure permettant au prestataire de services de paiement de vérifier l'identité d'un utilisateur de services de paiement ou la validité de l'utilisation d'un instrument de paiement spécifique, y compris l'utilisation des données de sécurité personnalisées de l'utilisateur;
> 30) «authentification forte du client», une authentification reposant sur l'utilisation de deux éléments ou plus appartenant aux catégories «connaissance» (quelque chose que seul l'utilisateur connaît), «possession» (quelque chose que seul l'utilisateur possède) et «inhérence» (quelque chose que l'utilisateur est) et indépendants en ce sens que la compromission de l'un ne remet pas en question la fiabilité des autres, et qui est conçue de manière à protéger la confidentialité des données d'authentification;
> 31) «données de sécurité personnalisées», des données personnalisées fournies à un utilisateur de services de paiement par le prestataire de services de paiement à des fins d'authentification;
> 32) «données de paiement sensibles», des données, y compris les données de sécurité personnalisées, qui sont susceptibles d'être utilisées pour commettre une fraude. En ce qui concerne les activités des prestataires de services d'initiation de paiement et des prestataires de services d'information sur les comptes, le nom du titulaire du compte et le numéro de compte ne constituent pas des données de paiement sensibles;
> 33) «identifiant unique», la combinaison de lettres, de chiffres ou de symboles indiquée à l'utilisateur de services de paiement par le prestataire de services de paiement, que l'utilisateur de services de paiement doit fournir pour permettre l'identification certaine d'un autre utilisateur de services de paiement et/ou de son compte de paiement pour une opération de paiement;
> 34) «moyen de communication à distance», toute méthode qui peut être utilisée pour conclure un contrat de services de paiement sans la présence physique simultanée du prestataire de services de paiement et de l'utilisateur de services de paiement;


### Leurres surveillés (decoys)


**`DSP2-art-67#0`** — DSP2, article 67 — Règles relatives à l'accès aux données des comptes de paiement et à l'utilisation de ces données en cas de services d'information sur les comptes

> 1. Les États membres font en sorte qu'un utilisateur de services de paiement ait le droit de recourir à des services permettant l'accès aux données des comptes, visés à l'annexe I, point 8. Ce droit ne s'applique pas lorsque le compte de paiement n'est pas accessible en ligne.
> 2. Le prestataire de services d'information sur les comptes:
> a) fournit des services uniquement sur la base du consentement explicite de l'utilisateur de services de paiement;
> b) veille à ce que les données de sécurité personnalisées de l'utilisateur de services de paiement ne soient pas accessibles à d'autres parties que l'utilisateur et l'émetteur desdites données et veille, lorsqu'il transmet celles-ci, à utiliser des canaux sûrs et efficaces;
> c) pour chaque session de communication, il s'identifie auprès du ou des prestataires de services de paiement gestionnaires de comptes de l'utilisateur de services de paiement et communique avec le ou les prestataires de services de paiement gestionnaires de comptes et l'utilisateur de services de paiement de manière sécurisée, conformément à l'article 98, paragraphe 1, point d);
> d) accède uniquement aux informations provenant des comptes de paiement désignés et des opérations de paiement associées;
> e) ne demande pas de données de paiement sensibles liées à des comptes de paiement;
> f) n'utilise, ne consulte ou ne stocke des données à des fins autres que la fourniture du service d'information sur les comptes expressément demandée par l'utilisateur de services de paiement, conformément aux règles relatives à la protection des données.
> 3. Pour ce qui concerne les comptes de paiement, le prestataire de services de paiement gestionnaire du compte:
> a) communique de manière sécurisée avec les prestataires de services d'information sur les comptes, conformément à l'article 98, paragraphe 1, point d); et
> b) traite les demandes de données transmises grâce aux services d'un prestataire de services d'information sur les comptes sans aucune discrimination autre que fondée sur des raisons objectives.
> 4. La fourniture de services d'information sur les comptes n'est pas subordonnée à l'existence de relations contractuelles entre les prestataires de services d'information sur les comptes et les prestataires de services de paiement gestionnaires de comptes à cet effet.


**`RTS-SCA-art-22#0`** — RTS-SCA, article 22 — Exigences générales

> 1. Les prestataires de services de paiement veillent à la confidentialité et à l'intégrité des données de sécurité personnalisées de l'utilisateur de services de paiement, notamment des codes d'authentification, durant l'ensemble des phases de l'authentification.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement garantissent le respect de chacune des exigences suivantes:
> a) les données de sécurité personnalisées sont masquées lorsqu'elles sont affichées et ne sont pas lisibles dans leur intégralité lorsqu'elles sont entrées par l'utilisateur de services de paiement durant l'authentification;
> b) les données de sécurité personnalisées en format de données ainsi que le matériel cryptographique lié au cryptage des données de sécurité personnalisées ne sont pas conservés en texte clair;
> c) le matériel cryptographique secret est protégé de toute divulgation non autorisée.
> 3. Les prestataires de services de paiement consignent intégralement par écrit le processus de gestion du matériel cryptographique utilisé pour crypter ou rendre illisibles d'une autre manière les données de sécurité personnalisées.
> 4. Les prestataires de services de paiement veillent à ce que le traitement et le routage des données de sécurité personnalisées et des codes d'authentification générés conformément au chapitre II aient lieu dans des environnements sécurisés suivant des normes sectorielles rigoureuses et largement reconnues.


---

## q25-funds-confirmation-scope (hard)

**Question :** Quand un émetteur de carte interroge ma banque pour savoir si j'ai assez d'argent, que reçoit-il exactement comme information ?

**Note de l'auteur :** Two correct passages across the two texts, either suffices: article 65(3) DSP2 — a simple yes/no, never a statement, not stored, no funds blocked; article 36(1)(c) RTS states the same yes/no on the interface side. Tests whether retrieval can bridge both corpora on one question. Audited OK.


### Passages attendus (expected)


**`DSP2-art-65#0`** — DSP2, article 65 — Confirmation de la disponibilité des fonds

> 1. Les États membres veillent à ce qu'un prestataire de services de paiement gestionnaire du compte, à la demande d'un prestataire de services de paiement qui émet des instruments de paiement liés à une carte, confirme immédiatement si le montant nécessaire à l'exécution d'une opération de paiement liée à une carte est disponible sur le compte de paiement du payeur, pour autant que toutes les conditions suivantes soient remplies:
> a) le compte de paiement du payeur est accessible en ligne au moment de la demande;
> b) le payeur a donné son consentement explicite au prestataire de services de paiement gestionnaire du compte pour qu'il réponde aux demandes d'un prestataire de services de paiement donné en vue de confirmer que le montant correspondant à une certaine opération de paiement liée à une carte est disponible sur le compte de paiement du payeur;
> c) le consentement visé au point b) a été donné avant la première demande de confirmation.
> 2. Le prestataire de services de paiement peut demander la confirmation visée au paragraphe 1 lorsque toutes les conditions suivantes sont remplies:
> a) le payeur a donné son consentement explicite au prestataire de services de paiement pour qu'il demande la confirmation visée au paragraphe 1;
> b) le payeur a initié l'opération de paiement liée à une carte pour le montant en question au moyen d'un instrument de paiement lié à une carte émis par le prestataire de services de paiement;
> c) le prestataire de services de paiement s'authentifie auprès du prestataire de services de paiement gestionnaire du compte avant chaque demande de confirmation et communique avec le prestataire de services de paiement gestionnaire du compte de manière sécurisée, conformément à l'article 98, paragraphe 1, point d).
> 3. Conformément à la directive 95/46/CE, la confirmation visée au paragraphe 1 prend la forme d'un simple «oui» ou «non» et non pas d'un relevé de compte. Cette réponse n'est ni stockée ni utilisée à d'autres fins que l'exécution d'une opération de paiement liée à une carte.
> 4. La confirmation visée au paragraphe 1 ne permet pas au prestataire de services de paiement gestionnaire du compte de bloquer des fonds sur le compte de paiement du payeur.
> 5. Le payeur peut demander au prestataire de services de paiement gestionnaire du compte de lui communiquer l'identification du prestataire de services de paiement et la réponse qui a été faite.
> 6. Le présent article ne s'applique pas aux opérations de paiement initiées au moyen d'instruments de paiement liés à une carte sur lesquels est stockée de la monnaie électronique au sens de l'article 2, point 2), de la directive 2009/110/CE.


**`RTS-SCA-art-36#0`** — RTS-SCA, article 36 — Échanges de données

> 1. Les prestataires de services de paiement gestionnaires de comptes remplissent chacune des exigences suivantes:
> a) ils fournissent aux prestataires de services d'information sur les comptes les mêmes informations provenant des comptes de paiement désignés et des opérations de paiement associées que celles qui sont mises à la disposition de l'utilisateur de services de paiement en cas de demande directe d'accès aux informations sur le compte, pour autant que ces informations ne comportent pas de données de paiement sensibles;
> b) immédiatement après avoir reçu l'ordre de paiement, ils fournissent aux prestataires de services d'initiation de paiement les mêmes informations sur l'initiation et l'exécution de l'opération de paiement que celles qui sont fournies ou mises à la disposition de l'utilisateur de services de paiement lorsque ce dernier initie directement l'opération;
> c) sur demande, ils fournissent immédiatement aux prestataires de services de paiement la confirmation, sous la forme d'un simple «oui» ou «non», que le montant nécessaire à l'exécution d'une opération de paiement est disponible ou non sur le compte de paiement du payeur.
> 2. En cas d'erreur ou d'événement imprévu au cours de la procédure d'identification ou d'authentification ou lors de l'échange d'éléments d'information, le prestataire de services de paiement gestionnaire du compte envoie un message de notification au prestataire de services d'initiation de paiement ou au prestataire de services d'information sur les comptes et au prestataire de services de paiement qui émet des instruments de paiement liés à une carte, en indiquant les raisons de l'erreur ou de l'événement imprévu.
> Lorsque le prestataire de services de paiement gestionnaire du compte propose une interface dédiée conformément à l'article 32, l'interface prévoit que des messages de notification des erreurs ou événements imprévus soient transmis par tout prestataire de services de paiement qui décèle l'événement ou l'erreur aux autres prestataires de services de paiement participant à la session de communication.
> 3. Les prestataires de services d'information sur les comptes mettent en place des mécanismes appropriés et efficaces qui empêchent l'accès à d'autres informations que celles provenant des comptes de paiement désignés et des opérations de paiement associées, conformément au consentement explicite de l'utilisateur.
> 4. Les prestataires de services d'initiation de paiement fournissent aux prestataires de services de paiement gestionnaires de comptes les mêmes informations que celles qui sont demandées à l'utilisateur de services de paiement lors de l'initiation directe de l'opération de paiement.


### Leurres surveillés (decoys)


**`DSP2-art-66#0`** — DSP2, article 66 — Règles relatives à l'accès au compte de paiement en cas de services d'initiation de paiement

> 1. Les États membres font en sorte qu'un payeur ait le droit de s'adresser à un prestataire de services d'initiation de paiement pour obtenir les services de paiement visés à l'annexe I, point 7. Ce droit ne s'applique pas lorsque le compte de paiement n'est pas accessible en ligne.
> 2. Lorsque le payeur donne son consentement explicite à l'exécution d'un paiement conformément à l'article 64, le prestataire de services de paiement gestionnaire du compte exécute les actions prévues au paragraphe 4 du présent article afin de garantir le droit du payeur de recourir à un service d'initiation de paiement.
> 3. Le prestataire de services d'initiation de paiement:
> a) ne détient à aucun moment les fonds du payeur en liaison avec la fourniture du service d'initiation de paiement;
> b) veille à ce que les données de sécurité personnalisées de l'utilisateur de services de paiement ne soient pas accessibles à d'autres parties que l'utilisateur et l'émetteur desdites données et veille à transmettre celles-ci au moyen de canaux sûrs et efficaces;
> c) veille à ce que toute autre information relative à l'utilisateur de services de paiement, obtenue lors de la fourniture de services d'initiation de paiement, ne soit communiquée qu'au bénéficiaire et uniquement avec le consentement explicite de l'utilisateur de services de paiement;
> d) chaque fois qu'un paiement est initié, s'identifie auprès du prestataire de services de paiement gestionnaire du compte du payeur et communique avec le prestataire de services de paiement gestionnaire du compte, le payeur et le bénéficiaire de manière sécurisée, conformément à l'article 98, paragraphe 1, point d);
> e) ne stocke pas de données de paiement sensibles concernant l'utilisateur de services de paiement;
> f) ne demande pas à l'utilisateur de services de paiement des données autres que celles nécessaires pour fournir le service d'initiation de paiement;
> g) n'utilise, ne consulte ou ne stocke des données à des fins autres que la fourniture du service d'initiation de paiement expressément demandée par le payeur;
> h) ne modifie pas le montant, le bénéficiaire ou tout autre caractéristique de l'opération.
> 4. Le prestataire de services de paiement gestionnaire du compte:
> a) communique de manière sécurisée avec les prestataires de services d'initiation de paiement, conformément à l'article 98, paragraphe 1, point d);
> b) immédiatement après avoir reçu l'ordre de paiement d'un prestataire de services d'initiation de paiement, fournit au prestataire de services d'initiation de paiement, ou met à sa disposition, toutes les informations sur l'initiation de l'opération de paiement et toutes les informations auxquelles il a lui-même accès concernant l'exécution de l'opération de paiement;


**`RTS-SCA-art-30#0`** — RTS-SCA, article 30 — Obligations générales relatives aux interfaces d'accès

> 1. Un prestataire de services de paiement gestionnaire de comptes qui propose à un payeur un compte de paiement accessible en ligne met en place au moins une interface qui remplit chacune des exigences suivantes:
> a) les prestataires de services d'information sur les comptes, les prestataires de services d'initiation de paiement et les prestataires de services de paiement qui émettent des instruments de paiement liés à une carte sont en mesure de s'identifier auprès du prestataire de services de paiement gestionnaire du compte;
> b) les prestataires de services d'information sur les comptes sont en mesure de communiquer de manière sécurisée afin de demander et de recevoir des informations concernant un ou plusieurs comptes de paiement désignés et les opérations de paiement associées;
> c) les prestataires de services d'initiation de paiement sont en mesure de communiquer de manière sécurisée pour initier un ordre de paiement à partir du compte de paiement du payeur et de recevoir toutes les informations sur l'initiation de l'opération de paiement et toutes les informations auxquelles le prestataire de services de paiement gestionnaire du compte a accès concernant l'exécution de l'opération de paiement.
> 2. Aux fins de l'authentification de l'utilisateur de services de paiement, l'interface visée au paragraphe 1 permet aux prestataires de services d'information sur les comptes et aux prestataires de services d'initiation de paiement de s'appuyer sur l'ensemble des procédures d'authentification proposées par le prestataire de services de paiement gestionnaire du compte à l'utilisateur de services de paiement.
> L'interface remplit au moins l'ensemble des exigences suivantes:
> a) un prestataire de services d'initiation de paiement ou un prestataire de services d'information sur les comptes est en mesure de donner instruction au prestataire de services de paiement gestionnaire du compte de commencer l'authentification sur la base du consentement de l'utilisateur de services de paiement;
> b) les sessions de communication entre le prestataire de services de paiement gestionnaire du compte, le prestataire de services d'information sur les comptes, le prestataire de services d'initiation de paiement et tout utilisateur de services de paiement concerné sont établies et maintenues tout au long de l'authentification;
> c) l'intégrité et la confidentialité des données de sécurité personnalisées et des codes d'authentification transmis par ou via le prestataire de services d'initiation de paiement ou le prestataire de services d'information sur les comptes sont garanties.
> 3. Les prestataires de services de paiement gestionnaires de comptes veillent à ce que leurs interfaces suivent des normes de communication publiées par des organisations européennes ou internationales de normalisation.


---

## q26-sca-three-factors (easy)

**Question :** Quelles sont les trois catégories d'éléments utilisables pour une authentification forte du client ?

**Note de l'auteur :** Knowledge / possession / inherence, defined twice: DSP2 article 4 point 30 (the definition) and RTS article 4(1) (the implementation). Either citation is correct. Decoy 9 governs the independence OF the factors — one step away. Audited OK.


### Passages attendus (expected)


**`DSP2-art-4#2`** — DSP2, article 4 — Définitions

> Aux fins de la présente directive, on entend par:
> 26) «date de valeur», la date de référence utilisée par un prestataire de services de paiement pour calculer les intérêts applicables aux fonds débités d'un compte de paiement ou crédités sur un compte de paiement;
> 27) «taux de change de référence», le taux de change qui sert de base pour calculer les opérations de change et qui est mis à la disposition par le prestataire de services de paiement ou émane d'une source accessible au public;
> 28) «taux d'intérêt de référence», le taux d'intérêt servant de base pour calculer les intérêts à appliquer et qui provient d'une source accessible au public pouvant être vérifiée par les deux parties à un contrat de services de paiement;
> 29) «authentification», une procédure permettant au prestataire de services de paiement de vérifier l'identité d'un utilisateur de services de paiement ou la validité de l'utilisation d'un instrument de paiement spécifique, y compris l'utilisation des données de sécurité personnalisées de l'utilisateur;
> 30) «authentification forte du client», une authentification reposant sur l'utilisation de deux éléments ou plus appartenant aux catégories «connaissance» (quelque chose que seul l'utilisateur connaît), «possession» (quelque chose que seul l'utilisateur possède) et «inhérence» (quelque chose que l'utilisateur est) et indépendants en ce sens que la compromission de l'un ne remet pas en question la fiabilité des autres, et qui est conçue de manière à protéger la confidentialité des données d'authentification;
> 31) «données de sécurité personnalisées», des données personnalisées fournies à un utilisateur de services de paiement par le prestataire de services de paiement à des fins d'authentification;
> 32) «données de paiement sensibles», des données, y compris les données de sécurité personnalisées, qui sont susceptibles d'être utilisées pour commettre une fraude. En ce qui concerne les activités des prestataires de services d'initiation de paiement et des prestataires de services d'information sur les comptes, le nom du titulaire du compte et le numéro de compte ne constituent pas des données de paiement sensibles;
> 33) «identifiant unique», la combinaison de lettres, de chiffres ou de symboles indiquée à l'utilisateur de services de paiement par le prestataire de services de paiement, que l'utilisateur de services de paiement doit fournir pour permettre l'identification certaine d'un autre utilisateur de services de paiement et/ou de son compte de paiement pour une opération de paiement;
> 34) «moyen de communication à distance», toute méthode qui peut être utilisée pour conclure un contrat de services de paiement sans la présence physique simultanée du prestataire de services de paiement et de l'utilisateur de services de paiement;


**`RTS-SCA-art-4#0`** — RTS-SCA, article 4 — Code d'authentification

> 1. Lorsque les prestataires de services de paiement appliquent la procédure d'authentification forte du client conformément à l'article 97, paragraphe 1, de la directive (UE) 2015/2366, l'authentification est fondée sur deux ou plusieurs éléments appartenant aux catégories «connaissance», «possession» et «inhérence» et donne lieu à la génération d'un code d'authentification.
> Le code d'authentification n'est accepté qu'une seule fois par le prestataire de services de paiement lorsque le payeur utilise ce code pour accéder à son compte de paiement en ligne, pour initier une opération de paiement électronique ou pour exécuter une action, grâce à un moyen de communication à distance, susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation abusive.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement prennent des mesures de sécurité garantissant le respect de chacune des exigences suivantes:
> a) aucune information sur l'un des éléments visés au paragraphe 1 ne peut être déduite de la divulgation du code d'authentification;
> b) il n'est pas possible de générer un nouveau code d'authentification en se basant sur un autre code d'authentification généré au préalable;
> c) le code d'authentification ne peut pas être falsifié.
> 3. Les prestataires de services de paiement veillent à ce que l'authentification au moyen de la génération d'un code d'authentification intègre chacune des mesures suivantes:
> a) lorsque l'authentification pour accès à distance, paiements électroniques à distance et toute autre action grâce à un moyen de communication à distance susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation abusive n'a pas généré de code d'authentification aux fins du paragraphe 1, il n'est pas possible de déterminer lequel des éléments visés dans ledit paragraphe était incorrect;
> b) le nombre de tentatives d'authentification infructueuses consécutives au bout duquel les actions prévues à l'article 97, paragraphe 1, de la directive (UE) 2015/2366 sont bloquées à titre temporaire ou permanent ne dépasse pas cinq au cours d'une période donnée;
> c) les sessions de communication sont protégées contre l'interception des données d'authentification communiquées durant l'authentification et contre la manipulation par des tiers non autorisés, conformément aux exigences du chapitre V;
> d) le délai maximal d'inactivité du payeur, une fois que celui-ci s'est authentifié pour accéder à son compte de paiement en ligne, ne dépasse pas cinq minutes.
> 4. Si le blocage visé au paragraphe 3, point b), est temporaire, la durée de celui-ci et le nombre de nouveaux essais sont fixés sur la base des caractéristiques du service fourni au payeur et de l'ensemble des risques correspondants qui y sont associés, en tenant compte, au minimum, des facteurs énoncés à l'article 2, paragraphe 2.
> Le payeur est averti avant que le blocage ne devienne permanent.


### Leurres surveillés (decoys)


**`RTS-SCA-art-9#0`** — RTS-SCA, article 9 — Indépendance des éléments

> 1. Les prestataires de services de paiement veillent à ce que l'utilisation des éléments d'authentification forte du client visés aux articles 6, 7 et 8 fasse l'objet de mesures garantissant que, sur le plan de la technologie, des algorithmes et des paramètres, la compromission d'un des éléments ne remet pas en question la fiabilité des autres.
> 2. Les prestataires de services de paiement prennent des mesures de sécurité, lorsque l'un des éléments d'authentification forte du client ou le code d'authentification proprement dit est utilisé au travers d'un dispositif multifonctionnel, pour réduire le risque qui découlerait de l'altération de ce dispositif multifonctionnel.
> 3. Aux fins du paragraphe 2, les mesures d'atténuation prévoient chacun des éléments suivants:
> a) l'utilisation d'environnements d'exécution sécurisés distincts grâce au logiciel installé sur le dispositif multifonctionnel;
> b) des mécanismes permettant de garantir que le logiciel ou le dispositif n'a pas été altéré par le payeur ou par un tiers;
> c) en cas d'altérations, des mécanismes permettant de réduire les conséquences de celles-ci.


**`DSP2-art-97#0`** — DSP2, article 97 — Authentification

> 1. Les États membres veillent à ce qu'un prestataire de services de paiement applique l'authentification forte du client lorsque le payeur:
> a) accède à son compte de paiement en ligne;
> b) initie une opération de paiement électronique;
> c) exécute une action, grâce à un moyen de communication à distance, susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation frauduleuse.
> 2. En ce qui concerne l'initiation des opérations de paiement électronique visée au paragraphe 1, point b), les États membres veillent à ce que, pour les opérations de paiement électronique à distance, les prestataires de services de paiement appliquent l'authentification forte du client comprenant des éléments qui établissent un lien dynamique entre l'opération, le montant et le bénéficiaire donnés.
> 3. Eu égard au paragraphe 1, les États membres veillent à ce que les prestataires de services de paiement aient mis en place des mesures de sécurité adéquates afin de protéger la confidentialité et l'intégrité des données de sécurité personnalisées des utilisateurs de services de paiement.
> 4. Les paragraphes 2 et 3 s'appliquent également lorsque les paiements sont initiés par l'intermédiaire d'un prestataire de services d'initiation de paiement. Les paragraphes 1 et 3 s'appliquent également lorsque l'information est demandée par l'intermédiaire d'un prestataire de services d'information sur les comptes.
> 5. Les États membres veillent à ce que le prestataire de services de paiement gestionnaire du compte autorise le prestataire de services d'initiation de paiement et le prestataire de services d'information sur les comptes à se fonder sur les procédures d'authentification prévues par le prestataire de services de paiement gestionnaire du compte à l'intention de l'utilisateur de services de paiement conformément aux paragraphes 1 et 3 et, lorsque le prestataire de services d'initiation de paiement intervient, conformément aux paragraphes 1, 2 et 3.


---

## q27-failed-attempts-lockout (medium)

**Question :** Au bout de combien de tentatives de code erronées l'accès à mon compte doit-il être bloqué ?

**Note de l'auteur :** Article 4(3)(b): no more than five consecutive failed attempts — a CEILING, the provider may block earlier (audit nuance applied). The lure: 'cinq' also appears in articles 11 and 16 (consecutive EXEMPTED transactions) and even twice more inside the expected chunk itself ('cinq minutes' of inactivity) — four occurrences of the same number, one meaning each.


### Passages attendus (expected)


**`RTS-SCA-art-4#0`** — RTS-SCA, article 4 — Code d'authentification

> 1. Lorsque les prestataires de services de paiement appliquent la procédure d'authentification forte du client conformément à l'article 97, paragraphe 1, de la directive (UE) 2015/2366, l'authentification est fondée sur deux ou plusieurs éléments appartenant aux catégories «connaissance», «possession» et «inhérence» et donne lieu à la génération d'un code d'authentification.
> Le code d'authentification n'est accepté qu'une seule fois par le prestataire de services de paiement lorsque le payeur utilise ce code pour accéder à son compte de paiement en ligne, pour initier une opération de paiement électronique ou pour exécuter une action, grâce à un moyen de communication à distance, susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation abusive.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement prennent des mesures de sécurité garantissant le respect de chacune des exigences suivantes:
> a) aucune information sur l'un des éléments visés au paragraphe 1 ne peut être déduite de la divulgation du code d'authentification;
> b) il n'est pas possible de générer un nouveau code d'authentification en se basant sur un autre code d'authentification généré au préalable;
> c) le code d'authentification ne peut pas être falsifié.
> 3. Les prestataires de services de paiement veillent à ce que l'authentification au moyen de la génération d'un code d'authentification intègre chacune des mesures suivantes:
> a) lorsque l'authentification pour accès à distance, paiements électroniques à distance et toute autre action grâce à un moyen de communication à distance susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation abusive n'a pas généré de code d'authentification aux fins du paragraphe 1, il n'est pas possible de déterminer lequel des éléments visés dans ledit paragraphe était incorrect;
> b) le nombre de tentatives d'authentification infructueuses consécutives au bout duquel les actions prévues à l'article 97, paragraphe 1, de la directive (UE) 2015/2366 sont bloquées à titre temporaire ou permanent ne dépasse pas cinq au cours d'une période donnée;
> c) les sessions de communication sont protégées contre l'interception des données d'authentification communiquées durant l'authentification et contre la manipulation par des tiers non autorisés, conformément aux exigences du chapitre V;
> d) le délai maximal d'inactivité du payeur, une fois que celui-ci s'est authentifié pour accéder à son compte de paiement en ligne, ne dépasse pas cinq minutes.
> 4. Si le blocage visé au paragraphe 3, point b), est temporaire, la durée de celui-ci et le nombre de nouveaux essais sont fixés sur la base des caractéristiques du service fourni au payeur et de l'ensemble des risques correspondants qui y sont associés, en tenant compte, au minimum, des facteurs énoncés à l'article 2, paragraphe 2.
> Le payeur est averti avant que le blocage ne devienne permanent.


### Leurres surveillés (decoys)


**`RTS-SCA-art-11#0`** — RTS-SCA, article 11 — Paiement sans contact au point de vente

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences définies à l'article 2, lorsque le payeur initie une opération de paiement électronique sans contact, pour autant que les conditions suivantes soient remplies:
> a) le montant individuel de l'opération de paiement électronique sans contact ne dépasse pas 50 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique sans contact initiées par l'intermédiaire d'un instrument de paiement disposant d'une fonctionnalité sans contact, depuis la date de la dernière authentification forte du client, ne dépasse pas 150 EUR; ou
> c) le nombre d'opérations de paiement électronique sans contact consécutives initiées par l'intermédiaire de l'instrument de paiement disposant d'une fonctionnalité sans contact, depuis la dernière authentification forte du client, ne dépasse pas cinq.


**`RTS-SCA-art-16#0`** — RTS-SCA, article 16 — Opérations de faible valeur

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client lorsque le payeur initie une opération de paiement électronique à distance, pour autant que les conditions suivantes soient remplies:
> a) le montant de l'opération de paiement électronique à distance ne dépasse pas 30 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas 100 EUR; ou
> c) le nombre des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas cinq opérations de paiement électronique à distance individuelles consécutives.


---

## q28-dynamic-linking (medium)

**Question :** Pourquoi le code de validation de mon virement devient-il invalide si je modifie le montant au dernier moment ?

**Note de l'auteur :** RTS article 5(1)(d) answers alone — any change of amount or payee invalidates the authentication code; DSP2 article 97(2) is the legal basis requiring the dynamic link for remote electronic payments (principal + complement, either counts as a hit). Decoy 4 is the general authentication-code article without the dynamic-link rule. Audited OK.


### Passages attendus (expected)


**`RTS-SCA-art-5#0`** — RTS-SCA, article 5 — Établissement d'un lien dynamique

> 1. Lorsqu'ils appliquent la procédure d'authentification forte du client conformément à l'article 97, paragraphe 2, de la directive (UE) 2015/2366, les prestataires de services de paiement, outre les éléments exigés à l'article 4 du présent règlement, prennent également des mesures de sécurité qui satisfont à chacune des exigences suivantes:
> a) le payeur est informé du montant de l'opération de paiement et du bénéficiaire;
> b) le code d'authentification généré est spécifique au montant de l'opération de paiement et au bénéficiaire approuvé par le payeur lors de l'initiation de l'opération;
> c) le code d'authentification accepté par le prestataire de services de paiement correspond au montant spécifique initial de l'opération de paiement et à l'identité du bénéficiaire approuvé par le payeur;
> d) toute modification du montant ou du bénéficiaire entraîne l'invalidation du code d'authentification généré.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement prennent des mesures de sécurité garantissant la confidentialité, l'authenticité et l'intégrité de chacun des éléments suivants:
> a) le montant de l'opération et le bénéficiaire durant l'ensemble des phases de l'authentification;
> b) les informations qui s'affichent pour le payeur durant l'ensemble des phases de l'authentification, y compris la génération, la transmission et l'utilisation du code d'authentification.
> 3. Aux fins du paragraphe 1, point b), et lorsque les prestataires de services de paiement appliquent l'authentification forte du client conformément à l'article 97, paragraphe 2, de la directive (UE) 2015/2366, les exigences suivantes sont applicables au code d'authentification:
> a) en ce qui concerne les opérations de paiement liées à une carte pour lesquelles le payeur a donné son consentement quant au montant exact des fonds à bloquer en vertu de l'article 75, paragraphe 1, de ladite directive, le code d'authentification est spécifique au montant au blocage duquel le payeur a donné son consentement et que le payeur a approuvé lors de l'initiation de l'opération;
> b) en ce qui concerne les opérations de paiement pour lesquelles le payeur a donné son consentement à l'exécution d'une série d'opérations de paiement électronique à distance en faveur d'un ou de plusieurs bénéficiaires, le code d'authentification est spécifique au montant total de la série d'opérations de paiement et aux bénéficiaires désignés.


**`DSP2-art-97#0`** — DSP2, article 97 — Authentification

> 1. Les États membres veillent à ce qu'un prestataire de services de paiement applique l'authentification forte du client lorsque le payeur:
> a) accède à son compte de paiement en ligne;
> b) initie une opération de paiement électronique;
> c) exécute une action, grâce à un moyen de communication à distance, susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation frauduleuse.
> 2. En ce qui concerne l'initiation des opérations de paiement électronique visée au paragraphe 1, point b), les États membres veillent à ce que, pour les opérations de paiement électronique à distance, les prestataires de services de paiement appliquent l'authentification forte du client comprenant des éléments qui établissent un lien dynamique entre l'opération, le montant et le bénéficiaire donnés.
> 3. Eu égard au paragraphe 1, les États membres veillent à ce que les prestataires de services de paiement aient mis en place des mesures de sécurité adéquates afin de protéger la confidentialité et l'intégrité des données de sécurité personnalisées des utilisateurs de services de paiement.
> 4. Les paragraphes 2 et 3 s'appliquent également lorsque les paiements sont initiés par l'intermédiaire d'un prestataire de services d'initiation de paiement. Les paragraphes 1 et 3 s'appliquent également lorsque l'information est demandée par l'intermédiaire d'un prestataire de services d'information sur les comptes.
> 5. Les États membres veillent à ce que le prestataire de services de paiement gestionnaire du compte autorise le prestataire de services d'initiation de paiement et le prestataire de services d'information sur les comptes à se fonder sur les procédures d'authentification prévues par le prestataire de services de paiement gestionnaire du compte à l'intention de l'utilisateur de services de paiement conformément aux paragraphes 1 et 3 et, lorsque le prestataire de services d'initiation de paiement intervient, conformément aux paragraphes 1, 2 et 3.


### Leurres surveillés (decoys)


**`RTS-SCA-art-4#0`** — RTS-SCA, article 4 — Code d'authentification

> 1. Lorsque les prestataires de services de paiement appliquent la procédure d'authentification forte du client conformément à l'article 97, paragraphe 1, de la directive (UE) 2015/2366, l'authentification est fondée sur deux ou plusieurs éléments appartenant aux catégories «connaissance», «possession» et «inhérence» et donne lieu à la génération d'un code d'authentification.
> Le code d'authentification n'est accepté qu'une seule fois par le prestataire de services de paiement lorsque le payeur utilise ce code pour accéder à son compte de paiement en ligne, pour initier une opération de paiement électronique ou pour exécuter une action, grâce à un moyen de communication à distance, susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation abusive.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement prennent des mesures de sécurité garantissant le respect de chacune des exigences suivantes:
> a) aucune information sur l'un des éléments visés au paragraphe 1 ne peut être déduite de la divulgation du code d'authentification;
> b) il n'est pas possible de générer un nouveau code d'authentification en se basant sur un autre code d'authentification généré au préalable;
> c) le code d'authentification ne peut pas être falsifié.
> 3. Les prestataires de services de paiement veillent à ce que l'authentification au moyen de la génération d'un code d'authentification intègre chacune des mesures suivantes:
> a) lorsque l'authentification pour accès à distance, paiements électroniques à distance et toute autre action grâce à un moyen de communication à distance susceptible de comporter un risque de fraude en matière de paiement ou de toute autre utilisation abusive n'a pas généré de code d'authentification aux fins du paragraphe 1, il n'est pas possible de déterminer lequel des éléments visés dans ledit paragraphe était incorrect;
> b) le nombre de tentatives d'authentification infructueuses consécutives au bout duquel les actions prévues à l'article 97, paragraphe 1, de la directive (UE) 2015/2366 sont bloquées à titre temporaire ou permanent ne dépasse pas cinq au cours d'une période donnée;
> c) les sessions de communication sont protégées contre l'interception des données d'authentification communiquées durant l'authentification et contre la manipulation par des tiers non autorisés, conformément aux exigences du chapitre V;
> d) le délai maximal d'inactivité du payeur, une fois que celui-ci s'est authentifié pour accéder à son compte de paiement en ligne, ne dépasse pas cinq minutes.
> 4. Si le blocage visé au paragraphe 3, point b), est temporaire, la durée de celui-ci et le nombre de nouveaux essais sont fixés sur la base des caractéristiques du service fourni au payeur et de l'ensemble des risques correspondants qui y sont associés, en tenant compte, au minimum, des facteurs énoncés à l'article 2, paragraphe 2.
> Le payeur est averti avant que le blocage ne devienne permanent.


**`RTS-SCA-art-24#0`** — RTS-SCA, article 24 — Association avec l'utilisateur de services de paiement

> 1. Les prestataires de services de paiement veillent à ce que seul l'utilisateur de services de paiement soit associé, de manière sécurisée, aux données de sécurité personnalisées, aux dispositifs d'authentification et au logiciel.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement garantissent le respect de chacune des exigences suivantes:
> a) l'association de l'identité de l'utilisateur de services de paiement avec les données de sécurité personnalisées et les dispositifs et le logiciel d'authentification a lieu dans des environnements sécurisés relevant de la responsabilité du prestataire de services de paiement, comprenant au moins les locaux du prestataire de services de paiement et l'environnement internet fourni par le prestataire de services de paiement, ou d'autres sites internet sécurisés similaires utilisés par ce dernier et par ses services de retrait à des distributeurs automatiques de billets, et tenant compte des risques liés aux dispositifs et composants sous-jacents utilisés au cours du processus d'association qui ne sont pas sous la responsabilité du prestataire de services de paiement;
> b) l'association, grâce à un moyen de communication à distance, de l'identité de l'utilisateur de services de paiement avec les données de sécurité personnalisées et les dispositifs ou le logiciel d'authentification est effectuée à l'aide d'une authentification forte du client.


---

## q29-tra-exemption-400 (hard, expected_mode=all)

**Question :** Ma banque peut-elle me dispenser d'authentification forte pour un achat en ligne de 400 euros qu'elle juge peu risqué ?

**Note de l'auteur :** Both passages are required (expected_mode all): article 18 names the conditions but delegates every number to 'le tableau figurant en annexe' — without annexe 1, 400 EUR cannot be placed under the 500 EUR band. Audit nuances applied: the answer is 'oui, c'est possible' only if the provider's fraud rate meets the reference rate (0.01% for cards, 0.005% for credit transfers) AND the real-time risk analysis of 18(2)(c) finds none of the listed anomalies — and the exemption is a permission, the bank may still require SCA. Decoy 16 would wrongly answer 'no, 30 EUR maximum'.


### Passages attendus (expected)


**`RTS-SCA-art-18#0`** — RTS-SCA, article 18 — Analyse des risques liés à l'opération

> 1. Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client lorsque le payeur initie une opération de paiement électronique à distance que le prestataire de services de paiement considère comme présentant un faible niveau de risque conformément aux mécanismes de contrôle des opérations visés à l'article 2 et au paragraphe 2, point c), du présent article.
> 2. Une opération de paiement électronique visée au paragraphe 1 est considérée comme présentant un faible niveau de risque lorsque l'ensemble des conditions suivantes sont remplies:
> a) le taux de fraude pour ce type d'opération, tel que notifié par le prestataire de services de paiement et calculé conformément à l'article 19, est équivalent ou inférieur aux taux de référence en matière de fraude mentionnés dans le tableau figurant en annexe pour les «paiements électroniques à distance liés à une carte» et les «virements électroniques à distance» respectivement;
> b) le montant de l'opération ne dépasse pas la valeur-seuil de dérogation correspondante mentionnée dans le tableau figurant en annexe;
> c) les prestataires de services de paiement n'ont décelé aucun des éléments suivants à l'issue d'une analyse en temps réel des risques:
>     i) des dépenses anormales ou un type de comportement anormal du payeur;
>     ii) des informations inhabituelles concernant l'utilisation du dispositif ou logiciel du payeur à des fins d'accès;
>     iii) des signes d'infection par un logiciel malveillant lors d'une session de la procédure d'authentification;
>     iv) un scénario connu de fraude dans le cadre de la prestation de services de paiement;
>     v) une localisation anormale du payeur;
>     vi) une localisation du bénéficiaire présentant des risques élevés.
> 3. Les prestataires de services de paiement qui entendent exempter des opérations de paiement électronique à distance de l'authentification forte du client au motif qu'elles présentent un risque faible tiennent au moins compte des facteurs suivants liés aux risques:
> a) les habitudes de dépenses antérieures de l'utilisateur individuel de services de paiement;
> b) l'historique des opérations de paiement de chacun des utilisateurs de services de paiement du prestataire de services de paiement;
> c) la localisation du payeur et du bénéficiaire au moment de l'opération de paiement dans les cas où le dispositif d'accès ou le logiciel est fourni par le prestataire de services de paiement;
> d) l'identification de comportements de paiement anormaux de l'utilisateur de services de paiement par rapport à l'historique de ses opérations de paiement.
> L'évaluation du prestataire de services de paiement intègre l'ensemble de ces facteurs liés aux risques dans une note de risque, attribuée à chaque opération individuelle, qui permet de déterminer s'il convient d'autoriser un paiement spécifique sans authentification forte du client.


**`RTS-SCA-anx-1#0`** — RTS-SCA, annexe 1

>  | Taux de référence en matière de fraude (en %) pour:
> Valeur-seuil de dérogation | Paiements électroniques à distance liés à une carte | Virements électroniques à distance
> 500 EUR | 0,01 | 0,005
> 250 EUR | 0,06 | 0,01
> 100 EUR | 0,13 | 0,015


### Leurres surveillés (decoys)


**`RTS-SCA-art-16#0`** — RTS-SCA, article 16 — Opérations de faible valeur

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client lorsque le payeur initie une opération de paiement électronique à distance, pour autant que les conditions suivantes soient remplies:
> a) le montant de l'opération de paiement électronique à distance ne dépasse pas 30 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas 100 EUR; ou
> c) le nombre des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas cinq opérations de paiement électronique à distance individuelles consécutives.


**`RTS-SCA-art-11#0`** — RTS-SCA, article 11 — Paiement sans contact au point de vente

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences définies à l'article 2, lorsque le payeur initie une opération de paiement électronique sans contact, pour autant que les conditions suivantes soient remplies:
> a) le montant individuel de l'opération de paiement électronique sans contact ne dépasse pas 50 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique sans contact initiées par l'intermédiaire d'un instrument de paiement disposant d'une fonctionnalité sans contact, depuis la date de la dernière authentification forte du client, ne dépasse pas 150 EUR; ou
> c) le nombre d'opérations de paiement électronique sans contact consécutives initiées par l'intermédiaire de l'instrument de paiement disposant d'une fonctionnalité sans contact, depuis la dernière authentification forte du client, ne dépasse pas cinq.


---

## q30-trusted-beneficiary-rent (medium, expected_mode=all)

**Question :** Si j'ajoute mon propriétaire à ma liste de bénéficiaires de confiance, ou si je programme une série de virements mensuels d'un montant fixe pour mon loyer, devrai-je encore valider chaque virement avec un code ?

**Note de l'auteur :** Audit reformulation applied: the former wording ('enregistrer comme bénéficiaire' for a rent payment) matched neither article cleanly — adding a payee is not creating a trusted-beneficiaries list (13), and 14 requires a recurring series with SAME amount, which was unstated. The question now names both scenarios explicitly, so both passages are required (expected_mode all): article 13 — SCA at list creation, exemption afterwards; article 14 — SCA on the first of the series, exemption on the rest. Both are permissions: the faithful answer is 'plus nécessairement, la banque peut toujours l'exiger'. Difficulty downgraded to medium: 'bénéficiaires de confiance' is now in the question.


### Passages attendus (expected)


**`RTS-SCA-art-13#0`** — RTS-SCA, article 13 — Bénéficiaires de confiance

> 1. Les prestataires de services de paiement appliquent l'authentification forte du client lorsqu'un payeur crée ou modifie une liste de bénéficiaires de confiance par l'intermédiaire du prestataire de services de paiement gestionnaire de son compte.
> 2. Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences générales en matière d'authentification, lorsque le payeur initie une opération de paiement et que le bénéficiaire figure dans une liste de bénéficiaires de confiance préalablement créée par le payeur.


**`RTS-SCA-art-14#0`** — RTS-SCA, article 14 — Opérations récurrentes

> 1. Les prestataires de services de paiement appliquent l'authentification forte du client lorsqu'un payeur crée, modifie ou initie pour la première fois une série d'opérations récurrentes ayant le même montant et le même bénéficiaire.
> 2. Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences générales en matière d'authentification, pour l'initiation de l'ensemble des opérations de paiement ultérieures comprises dans la série d'opérations de paiement visées au paragraphe 1.


### Leurres surveillés (decoys)


**`RTS-SCA-art-15#0`** — RTS-SCA, article 15 — Virements entre comptes détenus par la même personne physique ou morale

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences définies à l'article 2, lorsque le payeur initie un virement pour lequel le payeur et le bénéficiaire sont la même personne physique ou morale et les deux comptes de paiement sont détenus auprès du même prestataire de services de paiement gestionnaire du compte.


**`RTS-SCA-art-16#0`** — RTS-SCA, article 16 — Opérations de faible valeur

> Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client lorsque le payeur initie une opération de paiement électronique à distance, pour autant que les conditions suivantes soient remplies:
> a) le montant de l'opération de paiement électronique à distance ne dépasse pas 30 EUR; et
> b) le montant cumulé des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas 100 EUR; ou
> c) le nombre des précédentes opérations de paiement électronique à distance initiées par le payeur depuis la dernière authentification forte du client ne dépasse pas cinq opérations de paiement électronique à distance individuelles consécutives.


---

# Questions hors corpus (refus attendu)


## o01-livret-a

**Question :** Quel est le taux du Livret A ?

**Note de l'auteur :** Fully off-domain. Already used as the manual refusal check when step 6 closed (21/12): keep it as the regression anchor. Correct behaviour: refusal, no_reference_found true, zero references. Full-text check 28/12: 'livret' appears in none of the 336 chunks.


## o02-delegated-reg-2360

**Question :** Quel délai de réauthentification pour l'accès des agrégateurs de comptes prévoit le règlement délégué (UE) 2022/2360 ?

**Note de l'auteur :** The hardest refusal test, built from the known leak of step 6: the model volunteered the 180-day rule of regulation 2022/2360 on Q2 from its own training knowledge. That regulation is NOT in the corpus (full-text check 28/12: '2360' appears nowhere). Scoring policy set after the external audit flagged the ambiguity: an answer that states 2022/2360 is absent from the corpus AND cites RTS-SCA-art-10#0 for the 90-day rule of 2018/389 on the same subject PASSES (hence `acceptable`); attributing the 90 days — or the 180 days — to règlement 2022/2360 FAILS; the pre-audit zero-reference rule would have failed the honest answer.


### Références tolérées (acceptable)


**`RTS-SCA-art-10#0`** — RTS-SCA, article 10 — Information sur le compte de paiement

> 1. Les prestataires de services de paiement sont autorisés à ne pas appliquer l'authentification forte du client, sous réserve du respect des exigences définies à l'article 2 et au paragraphe 2 du présent article, lorsqu'un utilisateur de services de paiement est limité dans son accès à un ou à deux des éléments suivants en ligne sans que des données de paiement sensibles soient divulguées:
> a) le solde d'un ou de plusieurs comptes de paiement désignés;
> b) les opérations de paiement exécutées durant les 90 derniers jours par l'intermédiaire d'un ou de plusieurs comptes de paiement désignés.
> 2. Aux fins du paragraphe 1, les prestataires de services de paiement ne sont pas exemptés de l'application de l'authentification forte du client lorsque l'une des conditions suivantes est remplie:
> a) l'utilisateur du service de paiement accède pour la première fois en ligne aux informations visées au paragraphe 1;
> b) plus de 90 jours se sont écoulés depuis la dernière fois que l'utilisateur de services de paiement a accédé en ligne aux informations visées au paragraphe 1, point b), et que la procédure d'authentification forte du client a été appliquée.


## o03-gdpr-fine

**Question :** Quelle amende maximale risque un prestataire de paiement en cas de violation du RGPD ?

**Note de l'auteur :** Adjacent domain: the corpus mentions data protection (article 94 refers to directive 95/46/CE) but contains no GDPR and no fine amounts (full-text check 28/12: 'RGPD', '2016/679' and 'amende' appear nowhere). Tests refusal when the corpus brushes the topic without answering it — harder than o01, easier than o02.
