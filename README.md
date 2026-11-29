<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=28&pause=1000&color=00B4D8&center=true&vCenter=true&width=600&lines=🔐+Password+Recovery+Tool;ZIP+%26+PDF+Password+Cracker;Dictionary+%7C+Brute-force+%7C+Hybrid" alt="Typing SVG" />

<br/>

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge)
![Ethical](https://img.shields.io/badge/Use-Ethical%20Only-red?style=for-the-badge&logo=shield)

<br/>

> **A powerful, dark-themed GUI tool for recovering passwords from encrypted ZIP and PDF files.**  
> Built for cybersecurity students, ethical hackers, and CTF enthusiasts.

<br/>

---

</div>

## 📌 Table of Contents

- [About](#-about)
- [Features](#-features)
- [Attack Modes](#-attack-modes)
- [Installation](#-installation)
- [Usage](#-usage)
- [GUI Overview](#-gui-overview)
- [Wordlists](#-wordlists)
- [Tech Stack](#-tech-stack)
- [Disclaimer](#-disclaimer)

---

## 🧠 About

**Password Recovery Tool** is a Python-based desktop application that lets you recover lost passwords from your own encrypted **ZIP** and **PDF** files using three powerful attack strategies — all from a sleek, dark-themed GUI.

Whether you've forgotten a password on a personal archive, need to test file security as part of a CTF, or are studying password cracking as a cybersecurity concept — this tool gives you full control over the attack parameters without touching the command line.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🗜️ **ZIP Support** | Standard ZIP + AES-encrypted ZIP (WinZip/7-Zip AES) |
| 📄 **PDF Support** | User-password protected PDF files |
| 🎯 **3 Attack Modes** | Dictionary, Brute-force, Hybrid |
| 🧬 **Word Mutations** | Leet speak, case variants, number/special suffixes |
| ⚙️ **Custom Charset** | Build your own character set for brute-force |
| 📊 **Live Stats** | Real-time speed (pwd/s), tried count, elapsed time |
| 🛑 **Stop Anytime** | Clean stop — no data loss, no hanging threads |
| 📋 **Copy Result** | One-click copy of the recovered password |
| 🌙 **Dark Theme** | Easy on the eyes during long sessions |

---

## ⚔️ Attack Modes

### 1. 📖 Dictionary Attack
Loads a wordlist (`.txt`) and tries each word against the file. Optionally applies **mutations** to every word:

- 🔡 `Capitalise / UPPER / lower` — tries all case variants
- 🤖 `Leet substitutions` — `a→4`, `e→3`, `o→0`, `s→$`, `t→7`
- 🔢 `Append numbers` — `password0` through `password99` + common years (`2024`, `2025`, `2026`)
- ❗ `Append special chars` — `password!`, `password@`, `password_`, etc.

---

### 2. 💥 Brute-force Attack
Exhaustively generates every possible combination for a given character set and length range.

**Charset options:**
- `a–z` Lowercase
- `A–Z` Uppercase  
- `0–9` Digits
- `Space`
- `!@#$%^&*()-_+=` Special characters
- ✍️ **Custom chars** — type any characters to add to the set

---

### 3. 🔀 Hybrid Attack
Combines the best of both worlds — takes a wordlist and **appends/prepends brute-forced affixes** of configurable length.

```
password → password1  password!  password12  1password  !password ...
```

Perfect for real-world passwords that follow the pattern: `word + digits/symbols`.

---

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- pip

### 1. Clone the repository

```bash
git clone https://github.com/YourUsername/password-recovery-tool.git
cd password-recovery-tool
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**

| Library | Purpose |
|---|---|
| `pikepdf` | PDF password testing |
| `pyzipper` | AES-encrypted ZIP support |
| `tkinter` | GUI (included with Python) |

> 💡 Standard ZIP files work even without `pyzipper`. AES-ZIP (created by WinZip/7-Zip) requires it.

---

## 🚀 Usage

```bash
python recovery_tool.py
```

### Quick Start

1. Click **Browse** → select your `.zip` or `.pdf` file
2. Choose an **Attack Mode** (Dictionary / Brute-force / Hybrid)
3. Configure settings in the matching tab
4. Hit **▶ START**
5. Watch the live stats — password appears in the **Result** panel when found
6. Click **Copy password** 🎉

---

## 🖥️ GUI Overview

```
┌─────────────────────────────────────────────────────────────┐
│  🔐  Password Recovery Tool            ZIP & PDF            │
├──────────────────────────┬──────────────────────────────────┤
│  TARGET FILE             │  STATUS                          │
│  [file path........] [Browse]  Status:   Running            │
│                          │  Tried:    12,450                │
│  ATTACK MODE             │  Speed:    4,230 pwd/s           │
│  ● Dictionary            │  Elapsed:  2s                    │
│  ○ Brute-force           │  Last:     password42            │
│  ○ Hybrid                │                                  │
│                          │  PROGRESS                        │
│ ┌── Dictionary ─────────┐│  ████████░░░░░░  52.3%          │
│ │ Wordlist: [........]  ││                                  │
│ │ Mutations:            ││  RESULT                          │
│ │  ☑ Capitalise         ││  🔑 Password found:              │
│ │  ☑ Append numbers     ││     s3cr3t99                     │
│ │  ☐ Leet               ││  [Copy password]                 │
│ └───────────────────────┘│                                  │
│  [▶ START]  [■ STOP]     │                                  │
├──────────────────────────┴──────────────────────────────────┤
│  LOG                                              [Clear]    │
│  [14:02:01] ▶ Starting dictionary attack on vault.zip       │
│  [14:02:03] ✔ Password found: s3cr3t99  (2.1s)             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📚 Wordlists

This repo does **not** include wordlists (they're too large). Get them here:

| Wordlist | Source |
|---|---|
| **rockyou.txt** | [SecLists on GitHub](https://github.com/danielmiessler/SecLists/tree/master/Passwords) |
| **rockyou2024.txt** | [GitHub - Weakpass](https://weakpass.com/wordlist) |
| **Common passwords** | [danielmiessler/SecLists](https://github.com/danielmiessler/SecLists) |
| **Custom wordlist** | Generate with [CUPP](https://github.com/Mebus/cupp) (target-based) |

> 💡 **Pro tip:** For CTFs, `rockyou.txt` with mutations enabled catches ~80% of challenges.

---

## 🧰 Tech Stack

```
Python 3.8+
│
├── tkinter          → GUI framework (dark-themed)
├── pikepdf          → PDF password handling
├── pyzipper         → AES ZIP support
├── zipfile          → Standard ZIP (stdlib)
├── threading        → Non-blocking background cracking
├── itertools        → Brute-force combination generation
└── queue            → Thread-safe progress reporting
```

---

## 📁 Project Structure

```
password-recovery-tool/
│
├── recovery_tool.py      # Main application (single-file)
├── requirements.txt      # Python dependencies
├── README.md             # You are here
├── .gitignore            # Excludes wordlists, test files, cache
└── wordlists/
    └── .gitkeep          # Placeholder — add your own wordlists here
```

---

## ⚠️ Disclaimer

> This tool is intended **strictly for ethical and authorised use only.**
>
> - ✅ Recovering passwords from **your own files**
> - ✅ CTF challenges and security research
> - ✅ Educational purposes and cybersecurity coursework
> - ❌ Accessing files without explicit authorisation is **illegal**
>
> The author assumes **no responsibility** for misuse of this tool.  
> Always obtain proper permission before testing any file you do not own.

---

<div align="center">

Made with 🖤 by **RudraNoir**  
Cybersecurity Student @ Parul University, Vadodara

<br/>

[![GitHub](https://img.shields.io/badge/GitHub-RudraNoir-181717?style=for-the-badge&logo=github)](https://github.com/YourUsername)

<br/>

*If this helped you, drop a ⭐ — it means a lot!*

</div>
