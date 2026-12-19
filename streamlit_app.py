import streamlit as st
st.set_page_config(page_title="FASTA Analyzer", page_icon="🧬", layout="centered")

st.markdown("""
<style>
    .main { background-color: #f0f7ff; }
    h1 { color: #1a73e8; text-align: center; }
    .stButton>button { background-color: #1a73e8; color: white; border-radius: 12px; padding: 10px 25px; font-size: 16px; border: none; }
    .stButton>button:hover { background-color: #0d47a1; color: white; }
    .stTextArea textarea { border-radius: 12px; border: 2px solid #1a73e8; }
</style>
""", unsafe_allow_html=True)

st.markdown("# 🧬 FASTA ANALYZER")
st.markdown("### ✨ DNA & RNA Sequence Analyzer - Made for MPL Project")
st.markdown("---")
st.info("👇 Paste your FASTA sequence below and press Analyze")
from collections import Counter
import io

# --- Same Purple Theme like your EXE ---
st.set_page_config(page_title="FASTA ANALYZER", layout="wide")
st.markdown("""
<style>
.main { background-color: #f8f9ff; }
h1 { color: #6a1b9a; text-align: center; }
.stButton>button { background-color: #6a1b9a; color: white; border-radius: 20px; width: 100%; }
</style>
""", unsafe_allow_html=True)

st.title("FASTA ANALYZER")

# --- Helper Functions - Same Logic as EXE ---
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
choice = st.sidebar.radio("Select Option", ["Add Sequence", "Upload FASTA", "Analyze", "Compare Two", "Graphs", "Export Report"])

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
elif choice == "Compare Two":
    st.subheader("Compare Two Sequences")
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
        st.bar_chart({"A": c.get('A',0), "T": c.get('T',0), "G": c.get('G',0), "C": c.get('C',0)})
        st.write("GC vs AT %")
        st.bar_chart({"GC %": round(gc,2), "AT %": round(at,2)})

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
