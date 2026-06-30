#!/usr/bin/env python3
"""
CSCE 5200 - Project Phase 3
Query Processor: Vector Space Model with TF*IDF and Cosine Similarity.

Builds on Phase 1 (parser/tokenizer) and Phase 2 (indexer).
Processes all queries in topics.txt under three settings:
  1. Title only
  2. Title + Description
  3. Title + Narrative

Output files:
  vsm_output_title.txt          (Setting 1: Title only)
  vsm_output_title_desc.txt     (Setting 2: Title + Description)
  vsm_output_title_narr.txt     (Setting 3: Title + Narrative)
  vsm_output_all_settings.txt   (All 3 settings combined in one file)

Also computes Precision and Recall against main.qrels and prints them.

Usage:
  python infoRetrievalEngine.py [data_dir]
  data_dir : folder containing ft911_* files  (default: ./ft911)

Change paths at the bottom (__main__ block) if running on a different machine.

### The interactive term lookup as it is an infinite loop till we give the input as quit.
# To not have this problem i gave the interactive feature after the phase 3 code is run first.
"""

import os, re, sys, time, math
from collections import OrderedDict, defaultdict


############################################################
#PHASE 1 CODE (tokenizer, stemmer, stopwords, TREC parser)
#!/usr/bin/env python3
"""
CSCE 5200 - Project Phase 1
Parses TREC-format FT911 documents, applying tokenization, stopword removal, Porter stemming, and building term and document dictionaries.
Output: parser_output.txt
change paths on lines 194, 255 and lines 327 and 328 for the access the ft911 documents and output storage path .
"""

import os, re, sys
from collections import OrderedDict

#PORTER STEMMER IMPLEMENTATION
class PorterStemmer:
    #Python port of the given Porter.java
    def vowel(self, ch, prev):
        if ch in 'aeiou':
            return True
        if ch == 'y':
            return prev not in 'aeiou'
        return False

    def measure(self, stem):
        i, count, length = 0, 0, len(stem)
        while i < length:
            #skipping consonants
            while i < length:
                prev = stem[i-1] if i > 0 else 'a'
                if self.vowel(stem[i], prev):
                    break
                i += 1
            # skipping vowels
            i += 1
            while i < length:
                prev = stem[i-1] if i > 0 else '?'
                if not self.vowel(stem[i], prev):
                    break
                i += 1
            if i < length:
                count += 1
                i += 1
        return count

    def containsvowel(self, word):
        for i, ch in enumerate(word):
            prev = word[i-1] if i > 0 else 'a'
            if self.vowel(ch, prev):
                return True
        return False

    def _cvc(self, s):
        n = len(s)
        if n < 3:
            return False
        prev2 = s[n-2]
        if (not self.vowel(s[n-1], prev2)
                and s[n-1] not in 'wxy'
                and self.vowel(s[n-2], s[n-3])):
            if n == 3:
                return not self.vowel(s[0], '?')
            else:
                return not self.vowel(s[n-3], s[n-4])
        return False

    def has_suffix(self, word, suffix):
        if len(word) <= len(suffix):
            return None
        if len(suffix) > 1 and word[-2] != suffix[-2]:
            return None
        if word.endswith(suffix):
            return word[:-len(suffix)]
        return None

    def step1(self, s):
        if s.endswith('s'):
            for suf in ('sses', 'ies'):
                stem = self.has_suffix(s, suf)
                if stem is not None:
                    s = s[:-2]; break
            else:
                if len(s) == 1:
                    return ''
                if s[-2] != 's':
                    s = s[:-1]

        stem = self.has_suffix(s, 'eed')
        if stem is not None:
            if self.measure(stem) > 0:
                s = s[:-1]
        else:
            for suf in ('ed', 'ing'):
                stem = self.has_suffix(s, suf)
                if stem is not None and self.containsvowel(stem):
                    s = stem
                    if len(s) == 1:
                        return s
                    for suf2 in ('at', 'bl', 'iz'):
                        if self.has_suffix(s, suf2) is not None:
                            s += 'e'; break
                    else:
                        if len(s) >= 2 and s[-1] == s[-2] and s[-1] not in 'lsz':
                            s = s[:-1]
                        elif self.measure(s) == 1 and self._cvc(s):
                            s += 'e'
                    break

        stem = self.has_suffix(s, 'y')
        if stem is not None and self.containsvowel(stem):
            s = s[:-1] + 'i'
        return s

    def step2(self, s):
        pairs = [
            ('ational','ate'),('tional','tion'),('enci','ence'),('anci','ance'),
            ('izer','ize'),('iser','ize'),('abli','able'),('alli','al'),
            ('entli','ent'),('eli','e'),('ousli','ous'),('ization','ize'),
            ('isation','ize'),('ation','ate'),('ator','ate'),('alism','al'),
            ('iveness','ive'),('fulness','ful'),('ousness','ous'),('aliti','al'),
            ('iviti','ive'),('biliti','ble'),
        ]
        for suffix, replacement in pairs:
            stem = self.has_suffix(s, suffix)
            if stem is not None and self.measure(stem) > 0:
                return stem + replacement
        return s

    def step3(self, s):
        pairs = [
            ('icate','ic'),('ative',''),('alize','al'),('alise','al'),
            ('iciti','ic'),('ical','ic'),('ful',''),('ness',''),
        ]
        for suffix, replacement in pairs:
            stem = self.has_suffix(s, suffix)
            if stem is not None and self.measure(stem) > 0:
                return stem + replacement
        return s

    def step4(self, s):
        suffixes = [
            'al','ance','ence','er','ic','able','ible','ant','ement','ment','ent',
            'sion','tion','ou','ism','ate','iti','ous','ive','ize','ise',
        ]
        for suffix in suffixes:
            stem = self.has_suffix(s, suffix)
            if stem is not None and self.measure(stem) > 1:
                return stem
        return s

    def step5(self, s):
        if s.endswith('e'):
            if self.measure(s) > 1:
                s = s[:-1]
            elif self.measure(s) == 1:
                stem = s[:-1]
                if not self._cvc(stem):
                    s = stem
        if len(s) == 1:
            return s
        if s.endswith('ll') and self.measure(s) > 1:
            s = s[:-1]
        return s

    def strip_prefixes(self, s):
        for p in ('kilo','micro','milli','intra','ultra','mega','nano','pico','pseudo'):
            if s.startswith(p):
                return s[len(p):]
        return s

    def stem(self, word):
        s = word.lower()
        s = re.sub(r'[^a-z0-9]', '', s)
        if len(s) > 2:
            s = self.strip_prefixes(s)
            if s:
                s = self.step1(s)
                if s: s = self.step2(s)
                if s: s = self.step3(s)
                if s: s = self.step4(s)
                if s: s = self.step5(s)
        return s


#STOPWORD LIST (importing from given stopwordlist.txt with the path)

def load_stopwords(stopword_path):
    stopwords = set()
    with open(stopword_path, 'r', encoding='utf-8') as f:
        for line in f:
            word = line.strip()
            if word:
                stopwords.add(word.lower())
    return stopwords

STOPWORD_PATH = 'stopwordlist.txt'
STOPWORDS = load_stopwords(STOPWORD_PATH)
print(f"Loaded {len(STOPWORDS)} stopwords from {STOPWORD_PATH}")


#TOKENIZER
stemmer_instance = PorterStemmer()

def tokenize(text):
    #Tokenize text: make all lowercase, remove numbers, punctuation, stopwords, stem
    tokens = []
    # splitting on anything non alphanumeric
    parts = re.split(r'[^a-zA-Z0-9]+', text)
    for part in parts:
        word = part.lower()
        if len(word) < 2:
            continue
        if any(char.isdigit() for char in word):
            continue
        if word in STOPWORDS:
            continue
        stemmed = stemmer_instance.stem(word)
        if len(stemmed) < 2:
            continue
        if stemmed in STOPWORDS:
            continue
        tokens.append(stemmed)
    return tokens


#TREC FILE PARSER
def parse_trec_file(filepath):
    #Parsing a TREC-format file and returnning list of (docname, token_list) tuples
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    docs = []
    for doc_match in re.finditer(r'<DOC>(.*?)</DOC>', content, re.DOTALL):
        block = doc_match.group(1)

        # getting DOC NUMBERS
        m = re.search(r'<DOCNO>\s*(.*?)\s*</DOCNO>', block, re.DOTALL)
        if not m:
            continue
        docname = m.group(1).strip()
        # Collecting text from the TEXT and HEADLINE tags
        text_parts = []
        for tag in ('TEXT', 'HEADLINE'):
            for tm in re.finditer(rf'<{tag}>(.*?)</{tag}>', block, re.DOTALL):
                text_parts.append(tm.group(1))
        raw_text = ' '.join(text_parts)

        tokens = tokenize(raw_text)
        docs.append((docname, tokens))
    return docs


#MAIN FUNCTION

def main(data_dir='./ft911', output_path='parser_output.txt'):
    # FINDING AL THE ft911_* FILES (stored on our pc. change path when running with difereent path for thr files)
    data_files = sorted(
        f for f in os.listdir(data_dir) if re.match(r'ft911_', f)
    )
    if not data_files:
        print(f"No ft911 files found in {data_dir}", file=sys.stderr)
        sys.exit(1)
    all_docs = OrderedDict()
    for fname in data_files:
        fpath = os.path.join(data_dir, fname)
        print(f"Parsing file: {fname}")
        for docname, tokens in parse_trec_file(fpath):
            all_docs[docname] = tokens

    print(f"total noof documents parsed=    {len(all_docs)}")

    # building a term dictionary (insertion order = alphabetical order)
    all_terms = set()
    for tokens in all_docs.values():
        for tok in tokens:
            all_terms.add(tok)
    term_dict = OrderedDict()
    for term_id, term in enumerate(sorted(all_terms), 1):
        term_dict[term] = term_id

    # BUILDING  DOC DICTIONARY
    raw_doc_dict = {}
    for docname in all_docs.keys():
        m = re.search(r'FT911-(\d+)', docname)
        raw_doc_dict[docname] = int(m.group(1)) if m else 0
    doc_dict = OrderedDict(
        sorted(raw_doc_dict.items(), key=lambda kv: kv[1])
    )

    print(f"total noof unique terms=    {len(term_dict)}")
    print(f"Total noof documents=       {len(doc_dict)}")


    #OUTPUT PRINTING
    with open(output_path, 'w', encoding='utf-8') as out:
        #TERM DICTIONARY
        out.write("TERM DICTIONARY  (token : token_ID)\n")
        out.write("-" * 60 + "\n")
        for term, tid in sorted(term_dict.items()):
            out.write(f"  {term:<30} {tid}\n")
        out.write("\n")
        out.write("\n")

        # Document Dictionary
        out.write("-" * 60 + "\n")
        out.write("DOCUMENT DICTIONARY  (document_name : doc_ID)\n")
        out.write("-" * 60 + "\n")
        for docname, did in doc_dict.items():
            out.write(f"  {docname:<25} {did}\n")
        out.write("\n")
        out.write("\n")

        # Token Streams
        out.write("-" * 60 + "\n")
        out.write("DOCUMENT TOKEN STREAMS\n")
        out.write("-" * 60 + "\n")
        for docname in doc_dict.keys():
            did = doc_dict[docname]
            tokens = all_docs[docname]
            out.write(f"\nDocID: {did}  DocName: {docname}\n")
            out.write("  Tokens: " + " ".join(tokens) + "\n")

    print(f"output written to file: {output_path}")


def ph1main_test(test_file, output_path='parser_output.txt'):
    # Parse a single TREC test file and write parser_output.txt
    docs = parse_trec_file(test_file)
    if not docs:
        print(f"No documents found in {test_file}", file=sys.stderr)
        return

    all_docs = OrderedDict()
    for docname, tokens in docs:
        all_docs[docname] = tokens

    # Term dictionary
    all_terms = set()
    for tokens in all_docs.values():
        all_terms.update(tokens)
    term_dict = OrderedDict()
    for term_id, term in enumerate(sorted(all_terms), 1):
        term_dict[term] = term_id

    # Doc dictionary
    doc_dict = OrderedDict()
    for doc_id, docname in enumerate(all_docs.keys(), 1):
        doc_dict[docname] = doc_id

    print(f"total noof documents parsed=    {len(all_docs)}")
    print(f"total noof unique terms=        {len(term_dict)}")

    # Writing parser_output.txt
    with open(output_path, 'w', encoding='utf-8') as out:
        out.write("TERM DICTIONARY  (token : token_ID)\n")
        out.write("-" * 60 + "\n")
        for term, tid in sorted(term_dict.items()):
            out.write(f"  {term:<30} {tid}\n")
        out.write("\n\n")
        out.write("-" * 60 + "\n")
        out.write("DOCUMENT DICTIONARY  (document_name : doc_ID)\n")
        out.write("-" * 60 + "\n")
        for docname, did in doc_dict.items():
            out.write(f"  {docname:<25} {did}\n")
        out.write("\n\n")
        out.write("-" * 60 + "\n")
        out.write("DOCUMENT TOKEN STREAMS\n")
        out.write("-" * 60 + "\n")
        for docname, tokens in all_docs.items():
            did = doc_dict[docname]
            out.write(f"\nDocID: {did}  DocName: {docname}\n")
            out.write("  Tokens: " + " ".join(tokens) + "\n")
    print(f"output written to file: {output_path}")
    
    return all_docs, term_dict, doc_dict


if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] != '--test'):
    data_dir = sys.argv[1] if len(sys.argv) > 1 else './ft911'
    output = sys.argv[2] if len(sys.argv) > 2 else 'parser_output.txt'
   
    main(data_dir, output)



##########################################################################################
##########################################################################################


#PHASE 2 CODE (index builder, index writer, term lookup, main)
print("PHASE 2 CODE")
# parsing a single test file (non-FT911 format; docnames are whatever appears in the <DOCNO>, doc IDs are assigned sequentially)
def parse_test_file(filepath):
    #Return (all_docs, term_dict, doc_dict) from a single TREC-format test file.
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    all_docs = OrderedDict()
    for doc_match in re.finditer(r'<DOC>(.*?)</DOC>', content, re.DOTALL):
        block = doc_match.group(1)
        m = re.search(r'<DOCNO>\s*(.*?)\s*</DOCNO>', block, re.DOTALL)
        if not m:
            continue
        docname = m.group(1).strip()
        text_parts = []
        for tag in ('TEXT', 'HEADLINE'):
            for tm in re.finditer(rf'<{tag}>(.*?)</{tag}>', block, re.DOTALL):
                text_parts.append(tm.group(1))
        all_docs[docname] = tokenize(' '.join(text_parts))

    # Assigning sequential integer doc IDs (1, 2, 3 …)
    doc_dict = OrderedDict(
        (name, idx) for idx, name in enumerate(all_docs.keys(), 1)
    )

    # Building alphabetical term dict
    all_terms = sorted({tok for toks in all_docs.values() for tok in toks})
    term_dict = OrderedDict((t, i) for i, t in enumerate(all_terms, 1))

    return all_docs, term_dict, doc_dict


# INDEX BUILDER
def build_indices(all_docs, term_dict, doc_dict):
    #Building the  forward and inverted indices in the formats: 
    #Forward index  : { doc_id : { word_id : frequency } }
    #Inverted index : { word_id : { doc_id : frequency } }

    forward  = {}   # doc_id  - { word_id: freq }
    inverted = {}   # word_id - { doc_id:  freq }

    for docname, tokens in all_docs.items():
        did = doc_dict[docname]
        freq_map = defaultdict(int)        # word_id - count in this doc
        for tok in tokens:
            if tok in term_dict:
                freq_map[term_dict[tok]] += 1

        forward[did] = dict(freq_map)

        for wid, freq in freq_map.items():
            if wid not in inverted:
                inverted[wid] = {}
            inverted[wid][did] = freq

    return forward, inverted


# WRITING INDEX FILES
def write_forward_index(forward, path):
    #Format per line: docID: wordID1:freq1; wordID2:freq2; ...
    #Word IDs are listed in ascending order.
    with open(path, 'w', encoding='utf-8') as f:
        f.write("FORWARD INDEX  (docID: wordID:freq;)\n")
        f.write("-" * 60 + "\n")
        for did in sorted(forward.keys()):
            word_freqs = forward[did]
            entries = "; ".join(
                f"{wid}:{freq}"
                for wid, freq in sorted(word_freqs.items())
            )
            f.write(f"{did}: {entries};\n")


def write_inverted_index(inverted, path):
    #Format per line: wordID: docID1:freq1; docID2:freq2; ...
    #Doc IDs are listed in ascending order.
    with open(path, 'w', encoding='utf-8') as f:
        f.write("\nINVERTED INDEX  (wordID: docID:freq;)\n")
        f.write("-" * 60 + "\n")
        for wid in sorted(inverted.keys()):
            doc_freqs = inverted[wid]
            entries = "; ".join(
                f"{did}:{freq}"
                for did, freq in sorted(doc_freqs.items())
            )
            f.write(f"{wid}: {entries};\n")

# INTERACTIVE TERM LOOKUP
def term_lookup(term_dict, inverted):
    #we prompt the user to enter a word, stem it, look it up in the inverted index and print the posting list.
    #this operation loops until we type 'quit' or 'exit'

    print("\nINTERACTIVE TERM LOOKUP")
    print("Type a word to search or 'quit' to exit.\n")
    while True:
        raw = input("Enter term: ").strip()
        if raw.lower() in ('quit', 'exit', 'q'):
            print("Exiting lookup.")
            break
        if not raw:
            continue

        # Checking stopword
        low = raw.lower()
        if low in STOPWORDS:
            print(f"  '{raw}' is a stopword and was not indexed.\n")
            continue

        # Stemming
        stemmed = stemmer_instance.stem(low)
        if not stemmed or len(stemmed) < 2:
            print(f"  '{raw}' reduces to an empty/too-short stem.\n")
            continue

        # Lookingup in term dictionary
        if stemmed not in term_dict:
            print(f"  '{raw}' (stem: '{stemmed}') not found in dictionary.\n")
            continue

        wid = term_dict[stemmed]

        if wid not in inverted:
            print(f"  '{raw}' (stem: '{stemmed}', ID: {wid}) has no postings.\n")
            continue

        # Printing the posting list  e.g.  work (ID 432): 1:1 ; 2:1 ; 3:1
        postings = inverted[wid]
        posting_str = " ; ".join(
            f"{did}:{freq}" for did, freq in sorted(postings.items())
        )
        print(f"  {stemmed} (ID {wid}): {posting_str}\n")


# MAIN  (full corpus mode)

def ph2main(data_dir='./ft911',
         fwd_path='forward_index.txt',
         inv_path='inverted_index.txt'):
       
    data_files = sorted(
        f for f in os.listdir(data_dir) if re.match(r'ft911_', f)
    )
    if not data_files:
        print(f"No ft911 files found in {data_dir}", file=sys.stderr)
        sys.exit(1)

    #parsing all the documents
    all_docs = OrderedDict()
    for fname in data_files:
        fpath = os.path.join(data_dir, fname)
        print(f"Parsing: {fname}")
        for docname, tokens in parse_trec_file(fpath):
            all_docs[docname] = tokens

    print(f"Documents parsed: {len(all_docs)}")

    #building the term dictionary (alphabetical, IDs starting at 1)
    all_terms = sorted({tok for toks in all_docs.values() for tok in toks})
    term_dict = OrderedDict((t, i) for i, t in enumerate(all_terms, 1))

    #building doc dictionary (sorted by numeric FT911 ID)
    raw_doc = {}
    for docname in all_docs.keys():
        m = re.search(r'FT911-(\d+)', docname)
        raw_doc[docname] = int(m.group(1)) if m else 0
    doc_dict = OrderedDict(sorted(raw_doc.items(), key=lambda kv: kv[1]))
    print(f"Unique terms:     {len(term_dict)}")
    print(f"Documents:        {len(doc_dict)}")
    #Building indices (timed)
    t0 = time.time()
    forward, inverted = build_indices(all_docs, term_dict, doc_dict)
    elapsed = time.time() - t0
    print(f"Index built in {elapsed:.2f} seconds.")
    #size of forward and inverted index (number of doc,word pairs and word,doc pairs)
    fwd_entries = sum(len(v) for v in forward.values())
    inv_entries = sum(len(v) for v in inverted.values())
    #Writing index files
    write_forward_index(forward, fwd_path)
    write_inverted_index(inverted, inv_path)
    print(f"Forward index entries (doc,word pairs):   {fwd_entries}")
    print(f"Inverted index entries (word,doc pairs):  {inv_entries}")
    #printing the sizes of the output files in MB (for the full corpus mode)s
    print("inverted index size: ",os.path.getsize("inverted_index.txt")/(1024*1024), "MB")
    print("forward index size: ",os.path.getsize("forward_index.txt")/(1024*1024), "MB")
    print("parser output size: ",os.path.getsize("parser_output.txt")/(1024*1024), "MB")
    print("\n")
    #INTERACTIVE LOOKUP on the full corpus
    #term_lookup(term_dict, inverted)

# MAIN (test file mode  (--test <file>)) #USE FOR TESTING WITH A SMALL TREC FILE.
def main_test(test_file,
              fwd_path='forward_index.txt',
              inv_path='inverted_index.txt'):
   
   # We parse a small TREC test file, build indices, write them and then enter the interactive lookup loop.
  
    print(f"\nTest mode: indexing '{test_file}'\n")

    all_docs, term_dict, doc_dict = parse_test_file(test_file)

    print(f"Documents parsed: {len(all_docs)}")
    print(f"Unique terms:     {len(term_dict)}")

    # printing the word and document dictionaries to console
    print("\nWORD DICTIONARY:")
    for term, tid in term_dict.items():
        print(f"  {term:<25} {tid}")

    print("\nDOCUMENT DICTIONARY:")
    for dname, did in doc_dict.items():
        print(f"  {dname:<25} {did}")

    t0 = time.time()
    forward, inverted = build_indices(all_docs, term_dict, doc_dict)
    elapsed = time.time() - t0
    print(f"\nIndex built in {elapsed:.4f} seconds.")

    print(f"Unique terms:     {len(term_dict)}")
    print(f"Documents:        {len(doc_dict)}")
    #size of forward and inverted index (number of doc,word pairs and word,doc pairs)
    fwd_entries = sum(len(v) for v in forward.values())
    inv_entries = sum(len(v) for v in inverted.values())
    
    print("\n")
    #Writing index files and parser output
    write_forward_index(forward, fwd_path)
    write_inverted_index(inverted, inv_path)
    ph1main_test(test_file, 'parser_output.txt')
    
    #print statements
    print(f"Forward index entries (doc,word pairs):   {fwd_entries}")
    print(f"Inverted index entries (word,doc pairs):  {inv_entries}")
    #printing the sizes of the output files in MB (for the full corpus mode)s
    print("inverted index size: ",os.path.getsize("inverted_index.txt")/(1024*1024), "MB")
    print("forward index size: ",os.path.getsize("forward_index.txt")/(1024*1024), "MB")
    print("parser output size: ",os.path.getsize("parser_output.txt")/(1024*1024), "MB")
    #term_lookup(term_dict, inverted)


# ENTRY POINT
if __name__ == '__main__':
    #Test mode: python phase2.py --test testdata.txt
    if len(sys.argv) >= 2 and sys.argv[1] == '--test':
        test_file = sys.argv[2] if len(sys.argv) > 2 else 'testdata.txt'
        fwd = sys.argv[3] if len(sys.argv) > 3 else 'forward_index.txt'
        inv = sys.argv[4] if len(sys.argv) > 4 else 'inverted_index.txt'
        main_test(test_file, fwd, inv)

    #Full corpus mode: python phase2.py [data_dir] [fwd] [inv]
    else:
        data_dir = sys.argv[1] if len(sys.argv) > 1 else './ft911'
        fwd      = sys.argv[2] if len(sys.argv) > 2 else 'forward_index.txt'
        inv      = sys.argv[3] if len(sys.argv) > 3 else 'inverted_index.txt'
        ph2main(data_dir, fwd, inv)


############################################################
############################################################
# PHASE 3 CODE (Query Processor – Vector Space Model with TF*IDF & Cosine Similarity)
# 3.1  Topic (query) parser
def parse_topics(topics_path):
    """
    Parse topics.txt in TREC format.
    Returns a list of dicts:
      { 'num': str, 'title': str, 'desc': str, 'narr': str }
    """
    with open(topics_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    topics = []
    for top_match in re.finditer(r'<top>(.*?)</top>', content, re.DOTALL):
        block = top_match.group(1)

        # num
        m_num = re.search(r'<num>\s*Number:\s*(\d+)', block)
        num = m_num.group(1).strip() if m_num else ''

        # title  (text up to next tag)
        m_title = re.search(r'<title>(.*?)(?=<(?:desc|narr|/top)>|\Z)', block, re.DOTALL)
        title = m_title.group(1).strip() if m_title else ''

        # desc  (after "Description:" label)
        m_desc = re.search(r'<desc>\s*Description:\s*(.*?)(?=<(?:narr|/top)>|\Z)', block, re.DOTALL)
        desc = m_desc.group(1).strip() if m_desc else ''

        # narr  (after "Narrative:" label)
        m_narr = re.search(r'<narr>\s*Narrative:\s*(.*?)(?=</top>|\Z)', block, re.DOTALL)
        narr = m_narr.group(1).strip() if m_narr else ''

        topics.append({'num': num, 'title': title, 'desc': desc, 'narr': narr})

    return topics


# 3.2  Relevance judgments parser
def load_qrels(qrels_path):
    """
    Parse main.qrels.
    Returns dict: { topic_num_str : set_of_relevant_docnames }
    Only entries with relevancy == 1 are included.
    """
    qrels = defaultdict(set)
    with open(qrels_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 4:
                continue
            topic, _iter, docname, relevancy = parts[0], parts[1], parts[2], parts[3]
            if relevancy == '1':
                qrels[topic].add(docname)
    return qrels


# 3.3  Build full-corpus index (returns all_docs, term_dict, doc_dict,
#       forward, inverted) so Phase-3 can reuse Phase-2 structures.

def build_corpus_index(data_dir='./ft911'):
    """
    Parse all ft911_* files, build term/doc dicts and forward+inverted indices.
    Here we return: all_docs, term_dict, doc_dict, forward, inverted
    """
    data_files = sorted(
        f for f in os.listdir(data_dir) if re.match(r'ft911_', f)
    )
    if not data_files:
        print(f"No ft911_* files found in '{data_dir}'", file=sys.stderr)
        sys.exit(1)

    all_docs = OrderedDict()
    for fname in data_files:
        fpath = os.path.join(data_dir, fname)
        print(f"  [Ph3] Parsing: {fname}")
        for docname, tokens in parse_trec_file(fpath):
            all_docs[docname] = tokens

    print(f"  [Ph3] Documents parsed: {len(all_docs)}")

    # Term dictionary (alphabetical, IDs from 1)
    all_terms = sorted({tok for toks in all_docs.values() for tok in toks})
    term_dict = OrderedDict((t, i) for i, t in enumerate(all_terms, 1))

    # Doc dictionary (sorted by numeric suffix in FT911-XXXXX)
    raw_doc = {}
    for docname in all_docs.keys():
        m = re.search(r'FT911-(\d+)', docname)
        raw_doc[docname] = int(m.group(1)) if m else 0
    doc_dict = OrderedDict(sorted(raw_doc.items(), key=lambda kv: kv[1]))

    # Reverse mapping: integer doc_id  ->  docname
    id_to_docname = {did: dname for dname, did in doc_dict.items()}

    print(f"  [Ph3] Unique terms: {len(term_dict)}")

    t0 = time.time()
    forward, inverted = build_indices(all_docs, term_dict, doc_dict)
    print(f"  [Ph3] Index built in {time.time()-t0:.2f}s")

    return all_docs, term_dict, doc_dict, id_to_docname, forward, inverted


# 3.4  TF*IDF + Cosine Similarity retrieval
def compute_idf(term_dict, inverted, N):
    """
    Compute IDF for every term in the vocabulary.
    IDF(t) = log( N / df(t) )   [natural log; df = number of docs containing t]
    Returns dict: { word_id : idf_value }
    """
    idf = {}
    for wid in term_dict.values():
        df = len(inverted.get(wid, {}))
        if df > 0:
            idf[wid] = math.log(N / df)
        else:
            idf[wid] = 0.0
    return idf


def tfidf_doc_vectors(forward, idf):
    """
    Pre-compute L2-normalised TF*IDF document vectors.
    TF(t,d) = raw term frequency in document d.
    Returns dict: { doc_id : { word_id : tfidf_weight } }
    """
    doc_vectors = {}
    for did, wid_freq in forward.items():
        vec = {}
        for wid, tf in wid_freq.items():
            vec[wid] = tf * idf.get(wid, 0.0)

        # L2 normalisation
        norm = math.sqrt(sum(v*v for v in vec.values()))
        if norm > 0:
            vec = {wid: w / norm for wid, w in vec.items()}
        doc_vectors[did] = vec
    return doc_vectors


def vectorise_query(query_tokens, term_dict, idf):
    """
    Building a L2-normalised TF*IDF query vector from a list of (already stemmed) tokens.
    Returns dict: { word_id : tfidf_weight }
    """
    tf_map = defaultdict(int)
    for tok in query_tokens:
        if tok in term_dict:
            tf_map[term_dict[tok]] += 1

    vec = {}
    for wid, tf in tf_map.items():
        vec[wid] = tf * idf.get(wid, 0.0)

    # L2 normalisation
    norm = math.sqrt(sum(v*v for v in vec.values()))
    if norm > 0:
        vec = {wid: w / norm for wid, w in vec.items()}
    return vec


def cosine_similarity(q_vec, d_vec):
    #Dot product of two L2-normalised vectors == cosine similarity
    score = 0.0
    # Iterate over the shorter vector for efficiency
    if len(q_vec) > len(d_vec):
        q_vec, d_vec = d_vec, q_vec
    for wid, qw in q_vec.items():
        if wid in d_vec:
            score += qw * d_vec[wid]
    return score


def retrieve_ranked(query_tokens, term_dict, idf, doc_vectors, inverted):
    """
    Retrieve and rank ALL documents that share at least one query term
    Returns list of: (docname_int_id, cosine_score) sorted descending by score
    Uses the inverted index to find candidate documents (Figure 6.14 style)
    """
    q_vec = vectorise_query(query_tokens, term_dict, idf)
    if not q_vec:
        return []

    # Gathering candidate doc IDs via inverted index
    candidate_ids = set()
    for wid in q_vec:
        candidate_ids.update(inverted.get(wid, {}).keys())

    scores = []
    for did in candidate_ids:
        d_vec = doc_vectors.get(did, {})
        score = cosine_similarity(q_vec, d_vec)
        if score > 0:
            scores.append((did, score))

    scores.sort(key=lambda x: x[1], reverse=True)
    return scores


# 3.5 Output writer

def write_vsm_output(results_by_topic, id_to_docname, output_path, setting_label):
    """
    Write VSM output in the required format:
      TOPIC  <TAB>  DOCUMENT  <TAB>  UNIQUE#  <TAB>  COSINE_VALUE
    A header line identifies the setting.
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"Setting: {setting_label}\n")
        f.write("-" * 70 + "\n")
        for topic_num, ranked in results_by_topic:
            for rank, (did, score) in enumerate(ranked, start=1):
                docname = id_to_docname.get(did, str(did))
                f.write(f" {topic_num}\t{docname}\t{rank}\t{score:.6f}\n")
    print(f"  Written: {output_path}")


"""def write_combined_output(all_settings_results, id_to_docname, output_path):
   
    #Writing all three settings into a single combined output file with a clear separator between settings.
    #Format per line: TOPIC  DOCUMENT  UNIQUE#  COSINE_VALUE  (tab-separated)
    
    settings = [
        ("Setting 1: Title Only",               all_settings_results[0]),
        ("Setting 2: Title + Description",       all_settings_results[1]),
        ("Setting 3: Title + Narrative",         all_settings_results[2]),
    ]
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("VSM Output – All Three Query Settings\n")
        f.write("-" * 70 + "\n\n")
        for label, results_by_topic in settings:
            f.write(f"{'='*70}\n")
            f.write(f"  {label}\n")
            f.write(f"{'='*70}\n")
            for topic_num, ranked in results_by_topic:
                for rank, (did, score) in enumerate(ranked, start=1):
                    docname = id_to_docname.get(did, str(did))
                    f.write(f" {topic_num}\t{docname}\t{rank}\t{score:.6f}\n")
            f.write("\n")
    print(f"  Written combined: {output_path}")"""


# 3.6  Precision & Recall evaluation
def evaluate(results_by_topic, qrels, setting_label):
    """
    Compute precision and recall for each topic and print a summary table.
    Precision = |retrieved & relevant| / |retrieved|
    Recall    = |retrieved & relevant| / |relevant|
    """
    print(f"\n{'='*70}")
    print(f"  Performance Evaluation – {setting_label}")
    print(f"{'-'*70}")
    print(f"  {'Topic':<10} {'Retrieved':>10} {'Relevant':>10} {'Rel&Retr':>10} {'Precision':>12} {'Recall':>10}")
    print(f"  {'-'*64}")

    total_p, total_r, count = 0.0, 0.0, 0

    for topic_num, ranked in results_by_topic:
        retrieved_docs = {id_to_docname_global.get(did, str(did)) for did, _ in ranked}
        relevant_docs  = qrels.get(str(topic_num), set())

        n_retrieved = len(retrieved_docs)
        n_relevant  = len(relevant_docs)
        n_rel_retr  = len(retrieved_docs & relevant_docs)

        precision = n_rel_retr / n_retrieved if n_retrieved > 0 else 0.0
        recall    = n_rel_retr / n_relevant  if n_relevant  > 0 else 0.0

        print(f"  {topic_num:<10} {n_retrieved:>10} {n_relevant:>10} {n_rel_retr:>10} {precision:>12.4f} {recall:>10.4f}")
        total_p += precision
        total_r += recall
        count   += 1

    if count:
        print(f"  {'-'*64}")
        print(f"  {'MACRO AVG':<10} {'':>10} {'':>10} {'':>10} {total_p/count:>12.4f} {total_r/count:>10.4f}")
    print()


# 3.7  Phase 3 _main_
id_to_docname_global = {}

def ph3main(data_dir    = './ft911',
            topics_path = 'topics.txt',
            qrels_path  = 'main.qrels',
            out_title   = 'vsm_output_title.txt',
            out_desc    = 'vsm_output_title_desc.txt',
            out_narr    = 'vsm_output_title_narr.txt',):
            #out_combined= 'vsm_output_all_settings.txt'):

    global id_to_docname_global

    print("\n" + "-"*70)
    print("  PHASE 3 – Query Processor (Vector Space Model)")
    print("-"*70)

   # Step 1: Building corpus index 
    print("\n[Step 1] Building corpus index …")
    all_docs, term_dict, doc_dict, id_to_docname, forward, inverted = \
        build_corpus_index(data_dir)
    id_to_docname_global = id_to_docname
    N = len(doc_dict)

   # Step 2: Computing IDF & pre-building document vectors 
    print("\n[Step 2] Computing IDF and document TF*IDF vectors …")
    idf        = compute_idf(term_dict, inverted, N)
    doc_vectors = tfidf_doc_vectors(forward, idf)
    print(f"  Document vectors built for {len(doc_vectors)} documents.")

   # Step 3: Loading topics
    print("\n[Step 3] Loading topics …")
    topics = parse_topics(topics_path)
    print(f"  Loaded {len(topics)} topics from '{topics_path}'.")

   # Step 4: Loading relevance judgments
    print("\n[Step 4] Loading relevance judgments …")
    qrels = load_qrels(qrels_path)
    print(f"  Loaded qrels for {len(qrels)} topics.")

   # Step 5: Running retrieval for each setting 
    print("\n[Step 5] Running retrieval …")

    settings = [
        # (label, text_fn)  where text_fn(topic) -> raw text string to tokenize
        ("Title Only",
         lambda t: t['title']),
        ("Title + Description",
         lambda t: t['title'] + ' ' + t['desc']),
        ("Title + Narrative",
         lambda t: t['title'] + ' ' + t['narr']),
    ]

    all_settings_results = []

    for label, text_fn in settings:
        print(f"\n  --- {label} ---")
        results_by_topic = []
        for topic in topics:
            raw_text = text_fn(topic)
            query_tokens = tokenize(raw_text)
            ranked = retrieve_ranked(query_tokens, term_dict, idf,
                                 doc_vectors, inverted)
            results_by_topic.append((topic['num'], ranked))
            print(f"    Topic {topic['num']:>4}: {len(ranked)} documents retrieved "
                  f"(query tokens: {query_tokens[:6]}{'…' if len(query_tokens)>6 else ''})")
        all_settings_results.append(results_by_topic)

   # Step 6: Writing individual output files
    print("\n[Step 6] Writing output files …")
    write_vsm_output(all_settings_results[0], id_to_docname, out_title,    "Title Only")
    write_vsm_output(all_settings_results[1], id_to_docname, out_desc,     "Title + Description")
    write_vsm_output(all_settings_results[2], id_to_docname, out_narr,     "Title + Narrative")
    #write_combined_output(all_settings_results, id_to_docname, out_combined)

   # Step 7: Evaluation of performance
    print("\n[Step 7] Evaluating performance …")
    evaluate(all_settings_results[0], qrels, "Title Only")
    evaluate(all_settings_results[1], qrels, "Title + Description")
    evaluate(all_settings_results[2], qrels, "Title + Narrative")
    print("\nPhase 3 complete.\n")
    term_lookup(term_dict, inverted)


def ph3_test(test_file,
             topics_path='topics.txt',
             qrels_path='main.qrels',
             out_title='test_vsm_title.txt',
             out_desc='test_vsm_desc.txt',
             out_narr='test_vsm_narr.txt'):
    """
    Phase 3 TEST MODE:
    Uses a single small TREC file instead of full ft911 corpus.
    """

    print("\n" + "-"*70)
    print("  PHASE 3 – TEST MODE (Small File)")
    print("-"*70)

    # Step 1: Build index from TEST FILE (NOT full corpus)
    print("\n[Step 1] Building corpus index from test file…")
    all_docs, term_dict, doc_dict = parse_test_file(test_file)

    id_to_docname = {did: dname for dname, did in doc_dict.items()}
    global id_to_docname_global
    id_to_docname_global = id_to_docname 
    forward, inverted = build_indices(all_docs, term_dict, doc_dict)
    N = len(doc_dict)

    # Step 2
    print("\n[Step 2] Computing TF-IDF…")
    idf = compute_idf(term_dict, inverted, N)
    doc_vectors = tfidf_doc_vectors(forward, idf)

    # Step 3
    print("\n[Step 3] Loading topics…")
    topics = parse_topics(topics_path)

    # Step 4
    print("\n[Step 4] Loading qrels…")
    qrels = load_qrels(qrels_path)

    # Step 5
    print("\n[Step 5] Running retrieval…")

    settings = [
        ("Title Only", lambda t: t['title']),
        ("Title + Description", lambda t: t['title'] + ' ' + t['desc']),
        ("Title + Narrative", lambda t: t['title'] + ' ' + t['narr']),
    ]

    all_settings_results = []

    for label, text_fn in settings:
        print(f"\n--- {label} ---")
        results_by_topic = []

        for topic in topics:
            tokens = tokenize(text_fn(topic))
            ranked = retrieve_ranked(tokens, term_dict, idf, doc_vectors, inverted)
            results_by_topic.append((topic['num'], ranked))

        all_settings_results.append(results_by_topic)

    # Step 6
    print("\n[Step 6] Writing outputs…")
    write_vsm_output(all_settings_results[0], id_to_docname, out_title, "Title Only")
    write_vsm_output(all_settings_results[1], id_to_docname, out_desc, "Title + Description")
    write_vsm_output(all_settings_results[2], id_to_docname, out_narr, "Title + Narrative")

    # Step 7
    print("\n[Step 7] Evaluation…")
    evaluate(all_settings_results[0], qrels, "Title Only")
    evaluate(all_settings_results[1], qrels, "Title + Description")
    evaluate(all_settings_results[2], qrels, "Title + Narrative")
    print("\nPhase 3 TEST complete.\n")
    term_lookup(term_dict, inverted)



if __name__ == '__main__':
    # Test mode: python phase3.py --test testdata.txt
    if len(sys.argv) >= 2 and sys.argv[1] == '--test':
        test_file = sys.argv[2] if len(sys.argv) > 2 else 'testdata.txt'
        ph3_test(test_file) 
    # Full corpus + Phase 3 mode
    else:
        data_dir = sys.argv[1] if len(sys.argv) > 1 else './ft911'
        #Phase 3 query processing (builds its own index internally)
        ph3main(
            data_dir     = data_dir,
            topics_path  = 'topics.txt',
            qrels_path   = 'main.qrels',
            out_title    = 'vsm_output_title.txt',
            out_desc     = 'vsm_output_title_desc.txt',
            out_narr     = 'vsm_output_title_narr.txt',
            #out_combined = 'vsm_output_all_settings.txt',
        )
