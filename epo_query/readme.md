


# Fonctionnement des reqête . 

la pipeline des requêt à l'api des brevet européen ce fait en deux partie : d'aboords on query les numéro de brevet pour une catégorie partiuculière, par exmple pour l'horlogerie (ic = G04 and pn = EP 20250101 20251231 : c'sest la catégorie G04 en EP (europene ) entre la période  ) en 2025  

Cette requête nous donne un xml du style 

<?xml version="1.0" encoding="UTF-8"?><?xml-stylesheet type="text/xsl" href="../../style/exchange.xsl"?>
<ops:world-patent-data xmlns="http://www.epo.org/exchange" xmlns:ops="http://ops.epo.org" xmlns:xlink="http://www.w3.org/1999/xlink">
    <ops:biblio-search total-result-count="413" publications-count="100">
        <ops:query syntax="CQL">(ic = G04 and pn = EP) and pd within "20250101 20251231"</ops:query>
        <ops:range begin="1" end="100"/>
        <ops:search-result>
            <ops:publication-reference system="ops.epo.org" family-id="91737784">
                <document-id document-id-type="docdb">
                    <country>EP</country>
                    <doc-number>4671876</doc-number>
                    <kind>A1</kind>
                </document-id>
            </ops:publication-reference>
            <ops:publication-reference system="ops.epo.org" family-id="97914479">
                <document-id document-id-type="docdb">
                    <country>EP</country>
                    <doc-number>4671875</doc-number>
                    <kind>A1</kind>
                </document-id>


on a max 100 par xml ( et on peut acceder au 20000 première, ici , notre subset (catégorie date) à max 443 donc c'est bon => 4 reque^te de 100 et 1 pour les 43 qui reest )


Le but est d'avoir le numéro de Brevet de la catégorie : 
<doc-number>4671876</doc-number>


Après, on construit un datset avec les parties clé du brevé : le résummé et les revendication( claims ) grace aux deux reque^t. 


biblio.xml
         <abstract lang="fr">
                <p>L'invention concerne un procédé de modification des dimensions d'un corps (1, 5), notamment pour l'horlogerie, le procédé comportant une première étape de formation du corps (1, 5) dans un matériau initial (2) comprenant du silicium, de préférence en totalité, le corps (1, 5) comportant des évidements (3, 6) s'étendant depuis la surface vers l'intérieur du corps (1, 5), caractérisé en ce qu'il comprend une deuxième étape de croissance d'oxyde de silicium de type SiO&lt;sub>2&lt;/sub> à l'intérieur desdits évidements (3, 6), de manière à remplir les évidements et à déformer le corps (1, 5) afin de modifier ses dimensions.</p>
            </abstract>


claim.xml du brevet 4671876


<?xml version="1.0" encoding="UTF-8"?><?xml-stylesheet type="text/xsl" href="../../../../../style/pub-ftxt-claims.xsl"?>
<ops:world-patent-data xmlns="http://www.epo.org/exchange" xmlns:ops="http://ops.epo.org" xmlns:xlink="http://www.w3.org/1999/xlink"><ftxt:fulltext-documents xmlns="http://www.epo.org/fulltext" xmlns:ftxt="http://www.epo.org/fulltext"><ftxt:fulltext-document system="ops.epo.org" fulltext-format="text-only"><bibliographic-data><publication-reference data-format="docdb"><document-id><country>EP</country><doc-number>4671876</doc-number><kind>A1</kind></document-id></publication-reference></bibliographic-data><claims lang="FR"><claim><claim-text>1. Procédé de modification des dimensions d&apos;un corps (1, 5), notamment pour l&apos;horlogerie, le procédé comportant une première étape de formation du corps (1, 5) dans un matériau initial (2) comprenant du silicium, de préférence en totalité, le corps (1, 5) comportant des évidements (3, 6) s&apos;étendant depuis la surface vers l&apos;intérieur du corps (1, 5), caractérisé en ce qu&apos;il comprend une deuxième étape de croissance d&apos;oxyde de silicium de type SiO2 (4) à l&apos;intérieur desdits évidements (3, 6), de manière à remplir les évidements et à déformer le corps (1, 5) afin de modifier ses dimensions.</claim-text><claim-text>2. Procédé selon la revendication 1, caractérisé en ce que l&apos;étape de croissance d&apos;oxyde de silicium (4) est produite par oxydation thermique, de préférence réalisée entre 800 et 1200 °C, à l&apos;aide de vapeur d&apos;eau ou de gaz de dioxygène.</claim-text><claim-text>3. Procédé selon la revendication 1 ou 2, caractérisé en ce que les évidements (3, 6) ont des formes de tranchées.</claim-text><claim-text>4. Procédé selon la revendication 3, caractérisé en ce que les évidements (3, 6) ont une largeur sensiblement constante en profondeur.</claim-text><claim-text>5. Procédé selon la revendication 3, caractérisé en ce que les évidements (3, 6) ont une largeur variable en fonction de la profondeur de la tranchée.</claim-text><claim-text>6. Procédé selon l&apos;une quelconque des revendications précédentes, caractérisé en ce que les évidements (3, 6) sont agencés sur un côté du corps (1, 5), lors de la première étape, pour obtenir un corps (1, 5) courbe après la deuxième étape.</claim-text><claim-text>7. Procédé selon l&apos;une quelconque des revendications 1 à 5, caractérisé en ce que le les évidements (3, 6) sont répartis uniformément dans le corps (1, 5), de manière à former un corps (1, 5) dont le matériau initial (2) a une épaisseur sensiblement constante dans le corps (1, 5), lors de la première étape, pour obtenir un corps (1, 5) allongé axialement après la deuxième étape.</claim-text><claim-text>8. Procédé selon l&apos;une, quelconque, des revendications précédentes, caractérisé en ce que, lors de la première étape, les évidements (3, 6) sont creusés après la formation du corps (1, 5), par exemple grâce à un dispositif laser.</claim-text><claim-text>9. Procédé selon l&apos;une, quelconque, des revendications 1 à 7, caractérisé en ce que, lors de la première étape, les évidements (3, 6) sont creusés pendant la formation du corps (1, 5).</claim-text><claim-text>10. Procédé selon l&apos;une quelconque des revendications précédentes, caractérisé en ce que la première étape est effectuée via un processus de gravure ionique réactive profonde de type DRIE.</claim-text><claim-text>11. Procédé selon l&apos;une quelconque des revendications précédentes, caractérisé en ce que la première étape comprend un processus d&apos;oxydation-désoxydation pour agrandir les évidements (3, 6).</claim-text></claim></claims></ftxt:fulltext-document></ftxt:fulltext-documents></ops:world-patent-data>


Notre rapport peux se faire sur comparé les diffétents résultat en fonciont de nos donnée inlut: Quelle donnée choisir ? pour quel résultat ? pour notre cas particuelr : assitatn pour consillé juridique innovateur dans le domaine de l'horlegeire à Neuchatel
