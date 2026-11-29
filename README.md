<div align="center">

<img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/GUI-Tkinter-teal?style=for-the-badge"/>
<img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge"/>

<br/>

```
██████╗  █████╗ ███████╗███████╗██╗    ██╗ ██████╗ ██████╗ ██████╗
██╔══██╗██╔══██╗██╔════╝██╔════╝██║    ██║██╔═══██╗██╔══██╗██╔══██╗
██████╔╝███████║███████╗███████╗██║ █╗ ██║██║   ██║██████╔╝██║  ██║
██╔═══╝ ██╔══██║╚════██║╚════██║██║███╗██║██║   ██║██╔══██╗██║  ██║
██║     ██║  ██║███████║███████║╚███╔███╔╝╚██████╔╝██║  ██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚══════╝╚══════╝ ╚══╝╚══╝  ╚═════╝ ╚═╝  ╚═╝╚═════╝
         R E C O V E R Y   T O O L  —  Z I P  &  P D F
```

**A dark-themed Python GUI tool for ethical password recovery on encrypted ZIP and PDF files.**  
*Dictionary · Brute-force · Hybrid attacks — with live stats and mutation engine*

</div>

---

## ⚡ Features at a Glance

| Feature | Details |
|---|---|
| 🗜 **ZIP Support** | Standard ZIP + AES-256 encrypted ZIP (via `pyzipper`) |
| 📄 **PDF Support** | Full PDF password recovery via `pikepdf` |
| 📖 **Dictionary Attack** | Load any wordlist + apply smart mutations |
| 💥 **Brute-force Attack** | Custom charset · configurable min/max length |
| 🔀 **Hybrid Attack** | Wordlist base + brute-forced prefix/suffix combos |
| 🧬 **Mutation Engine** | Capitalise · Leet (a→4, e→3) · Append numbers · Append specials |
| 📊 **Live Stats** | Speed (pwd/s) · tried count · elapsed time · last tested password |
| 🎨 **Dark GUI** | Sleek dark-themed interface built entirely with `tkinter` |
| 🧵 **Non-blocking** | Attack runs on a background thread — UI stays fully responsive |
| 📋 **Copy Result** | One-click copy of the recovered password |

---

## 🖼 Screenshot

> *Add a screenshot of the running app here — `![screenshot](screenshot.png)`*

---

## 🗂 Project Structure

```
password-recovery-tool/
│
├── recovery_tool.py      # Main application — GUI + attack engines
├── requirements.txt      # Python dependencies
├── wordlists/            # Drop your .txt wordlists here (gitignored)
│   └── .gitkeep
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/YourUsername/password-recovery-tool.git
cd password-recovery-tool
```

### 2. Install dependencies

```bash
pip install pikepdf pyzipper
```

> `pikepdf` → PDF password testing  
> `pyzipper` → AES-encrypted ZIP support (standard ZIP works without it)

### 3. Run

```bash
python recovery_tool.py
```

---

## 🎯 Attack Modes

### 📖 Dictionary Attack
Tries every password in a `.txt` wordlist — one per line.  
Apply **mutations** to each word to massively expand coverage without a bigger file:

```
secret  →  Secret, SECRET, s3cr3t, secret1, secret!, secret2026 …
```

| Mutation | Example |
|---|---|
| Capitalise / UPPER / lower | `pass` → `Pass`, `PASS`, `pass` |
| Leet substitution | `elite` → `3l1t3` |
| Append numbers 0–99 | `admin` → `admin0` … `admin99` |
| Append common years | `admin` → `admin2024`, `admin2026` |
| Append special chars | `pass` → `pass!`, `pass@`, `pass#` |

### 💥 Brute-force Attack
Exhaustively generates every combination from a chosen charset:

- ✅ Lowercase `a–z`
- ✅ Uppercase `A–Z`
- ✅ Digits `0–9`
- ✅ Space
- ✅ Special chars `!@#$%^&*()`
- ✅ **Custom chars** — type any additional characters yourself

Set `Min length` and `Max length` to control the search space.

### 🔀 Hybrid Attack
Combines both approaches — wordlist words get a brute-forced prefix/suffix appended:

```
[ wordlist: "dragon" ] + [ affix charset: digits, length 2 ]
→  dragon00, dragon01 … 99dragon … 00dragon
```

---

## 📦 Dependencies

| Package | Purpose | Install |
|---|---|---|
| `pikepdf` | PDF password recovery | `pip install pikepdf` |
| `pyzipper` | AES-ZIP support | `pip install pyzipper` |
| `tkinter` | GUI (built into Python) | — |

> Both `pikepdf` and `pyzipper` are **optional** — the tool will warn you at startup and still run with standard ZIP if they're missing.

---

## 🔑 Recommended Wordlists

| Wordlist | Description | Link |
|---|---|---|
| **rockyou.txt** | 14M real-world passwords | [SecLists](https://github.com/danielmiessler/SecLists) |
| **common-passwords** | Top 10K common passwords | [SecLists](https://github.com/danielmiessler/SecLists) |
| **fasttrack.txt** | Penetration testing favourite | [Kali Linux](https://www.kali.org/) |

Place any `.txt` wordlist (one password per line) in the `wordlists/` folder and browse to it in the GUI.

---

## 🧰 Built With

- **Python 3.8+**
- **tkinter** — cross-platform GUI
- **pikepdf** — PDF handling
- **pyzipper** — AES ZIP handling
- **threading + queue** — non-blocking background attack

---

## 👤 Author

**RudraNoir**  
Cyber Security Student · Parul Institute of Engineering & Technology  

[![GitHub](https://img.shields.io/badge/GitHub-RudraNoir-181717?style=flat-square&logo=github)](https://github.com/YourUsername)

---

## ⚖️ Legal Disclaimer

> This tool is intended **strictly for authorised, ethical use** — recovering passwords from files you own or have explicit permission to test.  
>
> **Unauthorised access to encrypted files may be illegal** under the IT Act and applicable laws.  
> The author accepts **no responsibility** for misuse of this tool.

---

<div align="center">

Made with 🖤 for the cybersecurity community  
*If this helped you — drop a ⭐ on the repo!*

</div>
