import streamlit as st
import io
from collections import Counter
import matplotlib.pyplot as plt

# --- Same Purple Theme like your EXE ---
st.set_page_config(page_title="🧬FASTA ANALYZER", layout="wide")
st.markdown("""
<style>
.main { background-color: #f8f9ff; }
h1 { color: #6a1b9a; text-align: center; }
.stButton>button { background-color: #6a1b9a; color: white; border-radius: 20px; width: 100%; }
</style>
""", unsafe_allow_html=True)

st.title("🧬FASTA ANALYZER")

# --- Helper Functions ---
def parse_fasta(text):
    seqs = {}
    name = None
    seq = ""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(">"):
            if name:
                seqs[name] = seq
            name = line[1:]
            seq = ""
        else:
            seq += line.upper().strip()
    if name:
        seqs[name] = seq
    return seqs

def analyze_seq(seq):
    seq = seq.upper().replace("\n","").replace(" ","")
    length = len(seq)
    c = Counter(seq)
    gc = (c.get('G',0)+c.get('C',0))/length*100 if length>0 else 0
    at = (c.get('A',0)+c.get('T',0))/length*100 if length>0 else 0
    return length, c, gc, at

if "seqs" not in st.session_state:
    st.session_state.seqs = {}

# --- Sidebar = Same Buttons as EXE ---
st.sidebar.title("Menu")
choice = st.sidebar.radio("Select Option", ["Add Sequence", "Upload FASTA", "Analyze", "Compare two Sequence", "Find Motifs", "DNA Tools ", "Graphs", "Export Report"])

# 1. ADD SEQUENCE
if choice == "Add Sequence":
    st.subheader("Add Sequence")
    name = st.text_input("Sequence Name (e.g. seq1 Human Gene)")
    seq = st.text_area("Paste Sequence Here (A,T,G,C)", height=150)
    if st.button("Save Sequence"):
        if name and seq:
            st.session_state.seqs[name] = seq.upper().replace("\n","").replace(" ","")
            st.success(f"Saved: {name}")
        else:
            st.warning("Please write Name and Sequence both")
    if st.session_state.seqs:
        st.write("Saved Sequences:", list(st.session_state.seqs.keys()))

# 2. UPLOAD FASTA
elif choice == "Upload FASTA":
    st.subheader("Upload FASTA")
    uploaded = st.file_uploader("Choose FASTA file", type=["fasta","fa","txt"])
    if uploaded is not None:
        text = uploaded.read().decode("utf-8")
        parsed = parse_fasta(text)
        st.session_state.seqs.update(parsed)
        st.success(f"Uploaded! Found {len(parsed)} sequences: {list(parsed.keys())}")
        st.text_area("File Content", text, height=200)

# 3. ANALYZE
elif choice == "Analyze":
    st.subheader("Analyze")
    if not st.session_state.seqs:
        st.warning("First Add Sequence or Upload FASTA")
    else:
        for name, seq in st.session_state.seqs.items():
            length, c, gc, at = analyze_seq(seq)
            st.markdown(f"### {name}")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Length", length)
            col2.metric("GC %", f"{gc:.2f}%")
            col3.metric("AT %", f"{at:.2f}%")
            col4.metric("A Count", c.get('A',0))
            st.write(f"**T:** {c.get('T',0)} | **G:** {c.get('G',0)} | **C:** {c.get('C',0)}")
            st.write("Sequence:", seq[:300] + "..." if len(seq)>300 else seq)
            st.divider()

# 4. COMPARE TWO
elif choice == "Compare two Sequence":
    st.subheader("Compare two Sequence")
    if len(st.session_state.seqs) < 2:
        st.warning("You need at least 2 sequences. First Add or Upload them.")
        s1 = st.text_area("Sequence 1", height=100)
        s2 = st.text_area("Sequence 2", height=100)
        if st.button("Compare Now"):
            if s1 and s2:
                l1, c1, gc1, at1 = analyze_seq(s1)
                l2, c2, gc2, at2 = analyze_seq(s2)
                st.write(f"Seq1 - Length: {l1}, GC: {gc1:.2f}%")
                st.write(f"Seq2 - Length: {l2}, GC: {gc2:.2f}%")
                st.write(f"Length Difference: {abs(l1-l2)}")
                matches = sum(1 for a,b in zip(s1.upper(), s2.upper()) if a==b)
                sim = matches/min(l1,l2)*100 if min(l1,l2)>0 else 0
                st.success(f"Similarity: {sim:.2f}%")
    else:
        names = list(st.session_state.seqs.keys())
        n1 = st.selectbox("Select Sequence 1", names)
        n2 = st.selectbox("Select Sequence 2", names, index=1 if len(names)>1 else 0)
        if st.button("Compare Now"):
            seq1 = st.session_state.seqs[n1]
            seq2 = st.session_state.seqs[n2]
            l1, c1, gc1, at1 = analyze_seq(seq1)
            l2, c2, gc2, at2 = analyze_seq(seq2)
            col1, col2 = st.columns(2)
            col1.write(f"**{n1}** - Length: {l1}, GC: {gc1:.2f}%")
            col2.write(f"**{n2}** - Length: {l2}, GC: {gc2:.2f}%")
            st.write(f"Length Difference: {abs(l1-l2)} | GC Difference: {abs(gc1-gc2):.2f}%")
            matches = sum(1 for a,b in zip(seq1, seq2) if a==b)
            sim = matches/min(l1,l2)*100 if min(l1,l2)>0 else 0
            st.success(f"Similarity: {sim:.2f}%")
            
#4.5 Find Motif
elif choice == "Find Motifs":
  st.subheader("Find Motifs")
  if not st.session_state.seqs:
      st.warning("First Add or Upload a sequence")
  else:
      name = st.selectbox("Select Sequence", list(st.session_state.seqs.keys()))
      seq = st.session_state.seqs[name]
      motif = st.text_input("Enter Motif (e.g. ATG, TATA, AAAA)").upper()
      if st.button("Find Motif"):
         if not seq:
           st.warning("Please enter the FASTA sequence first")
         elif not motif:
           st.warning("Enter Motif, e.g, ATG")
         else:
           positions = []
           start = 0
           while True:
             idx = seq.find(motif, start)
             if idx == -1:
                break
             positions.append(idx + 1)
             start = idx + 1
           if positions:
             st.success(f"Motif '{motif}' found {len(positions)} times!")
             st.write(f"Positions (1-based): {positions}")
             st.write(f"Sequence Length: {len(seq)}")
           else:
             st.error(f"Motif '{motif}' not found in this sequence")
            
# 4.6 DNA TOOLS - Complement, Transcribe, Translate
elif choice == "DNA Tools":
    st.subheader("DNA Tools - Complement, RNA, Protein")
    if not st.session_state.seqs:
        st.warning("First Add or Upload a sequence")
    else:
        name = st.selectbox("Select Sequence", list(st.session_state.seqs.keys()))
        seq = st.session_state.seqs[name].upper()
        st.write(f"Original DNA: {seq}")

        # Validate
        valid = set("ATGC")
        if set(seq) - valid:
            st.error("Invalid Sequence! Only A, T, G, C allowed.")
        else:
            # 1. Complement
            comp_map = {"A": "T", "T": "A", "G": "C", "C": "G"}
            comp = "".join(comp_map[b] for b in seq)
            st.write(f"**Complement:** {comp}")

            # 2. Reverse Complement
            rev_comp = comp[::-1]
            st.write(f"**Reverse Complement:** {rev_comp}")

            # 3. Transcribe DNA to RNA
            rna = seq.replace("T", "U")
            st.write(f"**RNA (Transcribed):** {rna}")

            # 4. Translate DNA to Protein
            codon_table = {
                'TTT':'F','TTC':'F','TTA':'L','TTG':'L','CTT':'L','CTC':'L','CTA':'L','CTG':'L',
                'ATT':'I','ATC':'I','ATA':'I','ATG':'M','GTT':'V','GTC':'V','GTA':'V','GTG':'V',
                'TCT':'S','TCC':'S','TCA':'S','TCG':'S','CCT':'P','CCC':'P','CCA':'P','CCG':'P',
                'ACT':'T','ACC':'T','ACA':'T','ACG':'T','GCT':'A','GCC':'A','GCA':'A','GCG':'A',
                'TAT':'Y','TAC':'Y','TAA':'*','TAG':'*','CAT':'H','CAC':'H','CAA':'Q','CAG':'Q',
                'AAT':'N','AAC':'N','AAA':'K','AAG':'K','GAT':'D','GAC':'D','GAA':'E','GAG':'E',
                'TGT':'C','TGC':'C','TGA':'*','TGG':'W','CGT':'R','CGC':'R','CGA':'R','CGG':'R',
                'AGT':'S','AGC':'S','AGA':'R','AGG':'R','GGT':'G','GGC':'G','GGA':'G','GGG':'G'
            }
            protein = ""
            for i in range(0, len(seq)-2, 3):
                codon = seq[i:i+3]
                protein += codon_table.get(codon, "?")
            st.write(f"**Protein (Translated):** {protein}")

            # 5. Start and Stop Codons
            start_pos = []
            stop_pos = []
            for i in range(0, len(seq)-2):
                codon = seq[i:i+3]
                if codon == "ATG":
                    start_pos.append(i+1)
                if codon in ["TAA", "TAG", "TGA"]:
                    stop_pos.append(i+1)
            st.write(f"**Start Codon ATG at positions:** {start_pos if start_pos else 'Not Found'}")
            st.write(f"**Stop Codons TAA/TAG/TGA at positions:** {stop_pos if stop_pos else 'Not Found'}")
                    
# 5. GRAPHS
elif choice == "Graphs":
    st.subheader("Graphs")
    if not st.session_state.seqs:
        st.warning("First Add or Upload a sequence")
    else:
        name = st.selectbox("Select Sequence for Graph", list(st.session_state.seqs.keys()))
        seq = st.session_state.seqs[name]
        length, c, gc, at = analyze_seq(seq)
        st.write("Nucleotide Composition")
        fig, ax = plt.subplots(figsize=(5,2))
        ax.bar(["A", "T", "G", "C"], [c.get('A',0), c.get('T',0), c.get('G',0), c.get('C',0)], color=["#6a1b9a", "#ab47bc", "#7e57c2", "#ce93d8"])
        ax.set_xticklabels(["A", "T", "G", "C"], rotation=0, ha="center")
        st.pyplot(fig)

        st.write("GC vs AT %")
        fig2, ax2 = plt.subplots(figsize=(5,2))
        ax2.bar(["GC %", "AT %"], [round(gc,2), round(at,2)], color=["#6a1b9a", "#ab47bc"])
        ax2.set_xticklabels(["GC %", "AT %"], rotation=0, ha="center")
        st.pyplot(fig2)
      
# 6. EXPORT REPORT
elif choice == "Export Report":
    st.subheader("Export Report")
    if not st.session_state.seqs:
        st.warning("No data to export. First Add or Upload.")
    else:
        report = "FASTA ANALYZER - MPL PROJECT REPORT\n\n"
        for name, seq in st.session_state.seqs.items():
            length, c, gc, at = analyze_seq(seq)
            report += f"Sequence: {name}\nLength: {length}\nGC%: {gc:.2f}\nAT%: {at:.2f}\nA:{c.get('A',0)} T:{c.get('T',0)} G:{c.get('G',0)} C:{c.get('C',0)}\nSequence: {seq}\n\n"
        st.text_area("Report Preview", report, height=300)
        st.download_button("Download Report", report, file_name="report.txt")
