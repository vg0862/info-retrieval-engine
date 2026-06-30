# CSCE 5200 Project phase 2
# README
##Vyshnavi Gogineni 11796685

## ABSTRACT
This program implements a Text Parser, Index builder, index writer, interactive term lookup and a query processor for the FT911 document collection.
It processes TREC-format FT911 document collections to give the following:
* Term Dictionary: mapping each unique stemmed token to a unique integer ID
* Document Dictionary: mapping each document name to a unique integer ID
* Token Stream: for every parsed document
* Forward Index: mapping each document ID to its tokens and frequencies
* Inverted Index: mapping each term ID to the documents it appears in and their frequencies
* Interactive term lookup: allows users to ent4er a term and see which documents contain it and how many times.
* The phase 3 query processor for retrieving documents based on the settings: Title Only, Title + Description, and Title + Narrative. we are also generating output files for each setting, and doing a performance evaluation for each setting. The query processor will use the indices built by the previous steps to retrieve relevant documents for each query.



## Files Included
File                      Description 

Vyshnavi Googineni_11796685_projectPhase1.py            Main Python implementation of the Text Parser and Index Builder
parser_output.txt          Output file containing both dictionaries and token streams
forward_index.txt          Output file containing the forward index (docID: wordID:freq;)
inverted_index.txt         Output file containing the inverted index (wordID: docID:freq;)
vsm_output_title.txt       Output file for the "Title Only" setting
vsm_output_title_desc.txt  Output file for the "Title + Description" setting
vsm_output_title_narr.txt  Output file for the "Title + Narrative" setting  
README.md                 This file 


## Requirements
* Python (no external libraries used — I used only the standard library)
* The FT911 data files must be present in the same directory or specified via command line when running the program.
* A stopword list file (we used the provided stopword list path in our code). 
* The program is designed to be run in a specific order: first the text parser and index builder, then the query processor.
* The topic files must be present in the same directory or specified via command line when running the program.
* The relevance judgment files must be present in the same directory or specified via command line when running the program. 



# HOW TO RUN

### data files in the same directory
bash
### Specify the data directory and output file:
bash
python3 text_parser.py <data_directory> <output_file>
  Example:
    bash
    python3 text_parser.py ./ft911_data parser_output.txt

# How to run the program with a test file:
bash
cd <path to the directory containing the script and test file>
python filename.py --test <test_file_path>
## example:
    cd .
    py "info retrieval engine.py" --test .\testdata.txt

The program will:
1. Scan the given directory for all files matching ft911_
2. Parse each file, extracting individual <DOC> blocks
3. Apply tokenization, stopword removal and Porter stemming
4. Write parser_output.txt with the term dictionary, document dictionary and token streams
5. Write forward_index.txt and inverted_index.txt with the respective indices
6. Print statistics about the dataset and indexing process
7. Allow interactive term lookup to see which documents contain a given term and its frequency.
8. Generate output files for each query setting and perform performance evaluation.


## Document Preprocessing
### 1. Tokenization
* We read each <DOC> block and extract the content from <TEXT> and <HEADLINE> tags
* We split the text on all non alphabetic characters (punctuation, spaces, hyphens, etc)
* Remove all tokens that have numbers or are just entirely numbers
* Convert all tokens to lowercase
* Discard all tokens shorter than 2 characters

### 2. Stopword Removal
* In this step we eliminate stopwords from the given stopword list.(we use the path to the file to access the document contents.)

### 3. Stemming
* In this step we apply the Porter Stemming Algorithm (ported from the provided Porter.java / stemmer.h)
* we reduce words to their base stem form

### 4. Dictionary Construction
* Term Dictionary: assigns each unique stemmed token a unique integer ID (starting at 1)
* Document Dictionary: assigns each document name (DOCNO) a unique integer ID (starting at 1)

## Interactive term lookup
### The interactive term lookup as it is an infinite loop till we give the input as quit, so i moved it to be run at the end of the program.
After building the indices, the program allows the user to input a term. It will:
Enter term: everywhere
  'everywhere' is a stopword and was not indexed.

Enter term: profit
  profit (ID 22836): 3:1 ; 14:3 ; 16:1 ; 22:1 ; 23:6 ; 25:1 ; 27:1 ; 31:2 ; 32:1 ; 33:2 ; 34:3 ; 35:2 ; 46:3 ; 55:1 ; 63:2 ; 94:2 ; 112:1 ; 132:1 ; 136:2 ; 138:1 ; 141:10 ; 144:4 ; 145:4 ; 153:1 ; 154:4 ; 156:3 ; 160:1 ; 162:7 ; 163:3 ; 168:1 ; 169:4 ; 170:1 ; 171:3 ; 172:3 ; 173:1 ; 175:2 ; 176:2 ; 177:3 ; 178:1 ; 179:1 ; 184:8 ; 186:2 ; 214:1 ; 226:1 ; 245:1 ; 248:1 ; 250:1 ; 254:1 ; 255:2 ; 257:1 ; 272:1 ; 273:1 ; 308:1 ; 311:1 ; 317:2 ; 322:1 ; 325:1 ; 326:1 ; 327:1 ; 330:2 ; 340:5 ; 341:3 ; 361:1 ; 369:2 ; 370:4 ; 377:1 ; .............


## Output Format (parser_output.txt)

TERM DICTIONARY  (token : token_ID)
  aa                             1
  aaa                            2
  aachen                         3
  aaf                            4
  aah                            5

etc

DOCUMENT DICTIONARY  (document_name : doc_ID)
  FT911-1                   1
  FT911-2                   2
  FT911-3                   3
  FT911-4                   4
etc

DOCUMENT TOKEN STREAMS
DocID: 1  DocName: FT911-1
  Tokens: correc publish append articl frank fli shout sir frank whittl maiden flight british jet repli sir frank patent aircraft ga turbin bloodi design wasn year ago yesterdai british jet made minut flight raf cranwel lincolnshir celebr event mr eric winkl brown year test pilot prototyp gloster whittl jet mr geoffrei bone year engin mr charl mcclure year pilot return raf cranwel front restor meteor nf sir frank unabl attend ill health gloster whittl jet fly heinkel maiden flight august month british aircraft correc publish pictur gloster whittl jet page issu tuesdai bournemouth airport raf cranwel state caption ft correct jubile jet design

DocID: 2  DocName: FT911-2
  Tokens: correc publish append articl geevor uk mine group fight surviv canadian imperi bank commerc call pound loan extraordinari circumst januari suffer set back propos merger european mine financ luxembourg quot invest compani run problem ahead term announc march pre condition merger satisfi rais bank financ enlarg group termin manag agreem emf manag lion mine financ geevor remain talk emf parti result modifi propos monarch resourc uk quot mine group oper venezuela appoint mr anthoni ciali presid chief execut offic recent boardroom shake result departur director arriv mr michael beckett chairman mr beckett manag director consolid gold field mr ciali vice presid gold field mine corp subsidiari correc publish lion mine financ manag european mine financ report ft correct uk compani geevor merger hit rock pre condition

DocID: 3  DocName: FT911-3
  Tokens: contiga german ga group cent util bayernwerk yesterdai intend invest dollar year build ga distribu system east german state thuringia report result compani dividend remain unchang sale rose cent post tax profit fell slightli half current year sale rose cent mr jurgen weber vice chairman lufthansa german airlin todai expect successor chairman mr heinz ruhnau retir end mr weber technic director lufthansa board ft intern compani contiga plan east german project
etc

## Output Format (forward_index.txt)
FORWARD INDEX  (docID: wordID:freq;)
------------------------------------------------------------
1: 484:1; 553:2; 568:1; 1250:1; 1486:1; 1713:1; 1768:1; 3134:1; 3303:1; 3459:1; 3766:3; 3853:1; 4468:1; 4804:1; 5009:1; 6426:2; 6427:1; 6624:3; 7625:2; 9250:1; 9440:1; 9675:1; 10576:1; 10582:3; 10672:1; 10957:4; 11085:1; 11125:1; 11223:1; 11582:1; 11866:3; 13016:1; 13111:1; 14062:1; 14963:1; 15228:6; 15418:1; 16898:1; 17483:1; 17571:2; 18162:1; 18514:1; 18778:1; 19123:1; 19308:3; 19893:1; 21055:1; 21362:1; 21927:1; 21977:2; 22950:1; 23043:2; 23396:3; 24133:1; 24228:1; 24282:1; 26215:1; 26482:3; 27462:1; 28864:1; 29890:1; 29936:1; 30130:1; 31678:1; 32017:4; 32161:1; 32579:4; 32607:1
2: 496:1; 519:1; 1109:1; 1153:1; 1250:1; 1271:1; 1469:1; 1486:1; 1956:1; 2141:2; 2468:2; 3204:1; 4286:1; 4365:1; 4921:1; 5169:1; 5346:2; 5390:1; 5896:1; 5943:2; 6063:2; 6182:1; 6415:1; 6426:2; 6427:1; 7543:1; 7923:2; 9130:2; 9271:1; 9635:2; 9746:1; 9873:1; 10315:2; 10335:1; 10372:5; 11125:1; 11490:3; 11946:2; 12343:3; 13408:1; 14151:1; 14787:1; 15116:1; 16935:2; 17056:1; 17365:1; 17695:4; 17811:1; 18447:3; 18577:1; 18720:7; 18955:1; 19032:1; 19308:4; 20444:1; 20614:1; 21299:1; 22512:1; 22578:2; 22670:2; 22792:1; 22905:2; 23043:2; 23327:2; 23440:1; 23718:1; 24024:1; 24140:1; 24211:1; 24237:2; 24597:1; 24916:1; 25277:1; 25899:1; 25974:1; 27912:1; 27983:1; 28177:1; 28486:1; 28826:1; 28827:1; 30102:3; 31101:1; 31228:1
3: 562:1; 2369:1; 3202:1; 3977:1; 4832:3; 4921:2; 5943:2; 6248:2; 6935:1; 7923:1; 8125:1; 8158:1; 8235:1; 8742:2; 9211:1; 9798:1; 10200:1; 11125:1; 11223:2; 11624:4; 12343:1; 12636:1; 13113:1; 14630:1; 14691:1; 14787:1; 15483:1; 17295:2; 19308:3; 22096:1; 22466:1; 22836:1; 22855:1; 24024:1; 24140:1; 24237:1; 24263:1; 24720:2; 24892:1; 25083:2; 26637:1; 27462:1; 27951:1; 28377:1; 28616:1; 28665:1; 29127:1; 29307:1; 30197:1; 30900:1; 31228:1; 31785:2; 32579:2; 32607:1

## Output Format (inverted_index.txt)
INVERTED INDEX  (wordID: docID:freq;)
------------------------------------------------------------
1: 245:1; 710:2; 1456:2; 4288:1; 5120:2
2: 710:1; 2220:1
3: 780:2; 4943:1; 5032:1
4: 351:2; 4225:1
5: 1751:1
6: 4970:2
7: 4308:1; 4454:1
8: 1402:1; 2986:2
9: 19:1; 644:1; 2334:1; 2486:5; 2802:4; 2803:1; 4889:1; 5126:1

## Output Format (vsm_output_title.txt)
Setting: Title Only
----------------------------------------------------------------------
 352	FT911-3246	1	0.199993
 352	FT911-3618	2	0.168605
 352	FT911-4701	3	0.162516
 352	FT911-437	4	0.157017
 352	FT911-3866	5	0.130925
 352	FT911-1087	6	0.130502
 352	FT911-3772	7	0.118561
 352	FT911-2510	8	0.116275
 352	FT911-2267	9	0.116229

## Output Format (vsm_output_title_desc.txt)
Setting: Title + Description
----------------------------------------------------------------------
 352	FT911-437	1	0.176864
 352	FT911-3618	2	0.152781
 352	FT911-3246	3	0.15018
 352	FT911-3772	4	0.133547
 352	FT911-2510	5	0.130972
 352	FT911-63	6	0.127324

## Output Format (vsm_output_title_narr.txt)
Setting: Title + Narrative
----------------------------------------------------------------------
 352	FT911-91	1	0.132488
 352	FT911-3973	2	0.129821
 352	FT911-428	3	0.129695
 352	FT911-4569	4	0.116760
 352	FT911-4348	5	0.112034
 352	FT911-5293	6	0.111354
 352	FT911-5193	7	0.111328
 352	FT911-3917	8	0.109478



## IR engine design and implementation details:
* We implemented the Text Parser and Index Builder in a single Python script (Vyshnavi Googineni_11796685_projectPhase2.py) for simplicity and modularity.
* The program reads all files in the specified directory that match the pattern ft911_*, ensuring it processes the correct dataset.
* We use regular expressions to extract <DOC> blocks and the content within <TEXT> and <HEADLINE> tags for tokenization.
* Tokenization is done by splitting on non-alphabetic characters, converting to lowercase, and filtering out short tokens and tokens containing numbers.
* Stopword removal is performed using a provided stopword list, which is read into a set for efficient lookup.
* The Porter Stemming Algorithm is implemented in Python, closely following the logic of the provided Porter.java / stemmer.h, to reduce tokens to their base forms.  
* We maintain two dictionaries: one for terms (mapping stemmed tokens to unique IDs) and one for documents (mapping DOCNO to unique IDs).
* The forward index is built as a dictionary mapping document IDs to a list of (term ID, frequency) pairs, while the inverted index maps term IDs to a list of (document ID, frequency) pairs.
* After processing all documents, we write the term dictionary, document dictionary, token streams, forward index, and inverted index to their respective output files in a clear and structured format. 


## Phase 3 Query Processor working:
The Phase 3 Query Processor is designed to handle user queries and retrieve relevant documents based on the inverted index built in Phase 2. It takes a query, tokenizes it, applies the same preprocessing steps as the index builder, and then uses the inverted index to find matching documents. The results are ranked based on similarity scores and returned to the user.
the settings for the query processor are configured to use the same preprocessing steps and index as the index builder.

### Formula for cosine similarity:
Cosine Similarity = (A . B) / (||A|| * ||B||)
Where: A = TF IDF weighted Query vector (term frequencies in the query)
       B = TF IDF weighted Document vector (term frequencies in the document)

### formula for tf-idf weighting:
TF-IDF = TF * IDF 
Where: TF (Term Frequency) = Number of times a term appears in a document
       IDF (Inverse Document Frequency) = log(Total number of documents / Number of documents containing the term). 

### formula for L2 normalization:
L2 Normalization = sqrt(sum of squares of all term weights in the vector) 
Where: term weights are the TF-IDF values for each term in the document or query vector.
vector normalization: ||d|| = sqrt(sum of squares of all term weights in the document vector)
vector normalization: ||q|| = sqrt(sum of squares of all term weights in the query vector)

## Statistics on provided FT911 dataset we worked on(in both phases using the ft911 collection):
total noof documents parsed=    5368
total noof unique terms=    32837
Total noof documents=       5368
Index built in 0.52 seconds.
Forward index entries (doc,word pairs):   685996
Inverted index entries (word,doc pairs):  685996
inverted index size:  5.347696304321289 MB
forward index size:  5.688688278198242 MB
parser output size:  8.356229782104492 MB

## Performance evaluation:
Performance Evaluation – Title + Narrative
Topic       Retrieved   Relevant   Rel&Retr    Precision     Recall
352              3777         52          2       0.0005     0.0385
353              3395         22         10       0.0029     0.4545
354              2130         25          8       0.0038     0.3200
359              2671          6          1       0.0004     0.1667
 ----------------------------------------------------------------
MACRO AVG                                         0.0019     0.2449

 Performance Evaluation – Title + Description
----------------------------------------------------------------------
  Topic       Retrieved   Relevant   Rel&Retr    Precision     Recall
  ----------------------------------------------------------------
  352              1897         52          2       0.0011     0.0385
  353              1924         22          8       0.0042     0.3636
  354              2402         25          8       0.0033     0.3200
  359              1492          6          1       0.0007     0.1667
  ----------------------------------------------------------------
  MACRO AVG                                         0.0023     0.2222

 Performance Evaluation – Title Only
----------------------------------------------------------------------
  Topic       Retrieved   Relevant   Rel&Retr    Precision     Recall
  ----------------------------------------------------------------
  352              1116         52          2       0.0018     0.0385
  353               129         22          7       0.0543     0.3182
  354               452         25          7       0.0155     0.2800
  359               878          6          1       0.0011     0.1667
  ----------------------------------------------------------------
  MACRO AVG                                         0.0182     0.2008