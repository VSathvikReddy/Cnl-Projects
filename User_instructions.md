<style>
/* ---- Dark Theme Markdown Style (Forced) ---- */

body {
  background: #0d1117 !important;
  color: #c9d1d9 !important;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
  line-height: 1.65 !important;
  padding: 2rem !important;
}
/* Headings */
h1 strong {
  color: #b52828ff !important;   /* change this to whatever color you want */
  font-weight: 7000 !important;
}

h2, h3, h4, h5, h6 {
  color: #e6edf3 !important;
  margin-top: 1.6em !important;
  margin-bottom: 0.6em !important;
  font-weight: 600 !important;
}
h1{
  color: #2874b5ff !important;
  margin-top: 0.5em !important;
  margin-bottom: 0.6em !important;
  font-weight: 600 !important;
}
h1 {
  border-bottom: 1px solid #30363d !important;
  padding-bottom: .3em !important;
}
h2{
  color: #b52828ff !important;
  margin-top: 1.6em !important;
  margin-bottom: 0.6em !important;
  font-weight: 600 !important;
}

/* Paragraphs & Text */
p {
  margin: 0.9em 0 !important;
}
strong {
  color: #b43a3aff !important;
}
em {
  color: #73787eff !important;
}

/* Links */
a {
  color: #ff5858ff !important;
  text-decoration: none !important;
}
a:hover {
  text-decoration: underline !important;
}

/* Inline code */
code {
  background: #161b22 !important;
  color: #e6edf3 !important;
  padding: 2px 4px !important;
  border-radius: 4px !important;
  font-size: 0.95em !important;
}

/* Code blocks */
pre {
  background: #161b22 !important;
  padding: 1rem !important;
  border-radius: 6px !important;
  overflow-x: auto !important;
  border: 1px solid #30363d !important;
}

pre code {
  background: none !important;
  padding: 0 !important;
}

/* Blockquotes */
blockquote {
  border-left: 4px solid #30363d !important;
  padding-left: 1rem !important;
  color: #8b949e !important;
  margin: 1.2em 0 !important;
}

/* Lists */
ul, ol {
  margin: 0.8em 0 0.8em 1.2em !important;
}

li {
  margin: 0.4em 0 !important;
}

/* Tables */
table {
  border-collapse: collapse !important;
  width: 100% !important;
  margin: 1em 0 !important;
}

th, td {
  border: 1px solid #30363d !important;
  padding: 0.6em !important;
}

th {
  background: #161b22 !important;
  color: #e6edf3 !important;
}

/* Horizontal Rule */
hr {
  border: 0 !important;
  border-top: 1px solid #30363d !important;
  margin: 2em 0 !important;
}
.box {
  border: 1px solid #30363d;
  background: #161b22;
  padding: 1rem;
  border-radius: 6px;
  margin-top: 0 !important;   /* remove space on top */
  margin-bottom: 1rem !important; /* optional bottom spacing */
  color: #c9d1d9;
}
</style>


# <center>[Reverse Coding X ](https://unstop.com/hackathons/reverse-coding-x-shaastra-2026-iit-madras-1583413)— Prelims 2 <br>**User Guide**</center>
<center>Contest on:</center>

<center><b>12th December 2025</b></center>

---
<div class="box">
<h1>Quick Overview</h1>

This document covers how to attempt the **2 server-based reverse coding (named P1 and P2)**. 

- Connect to the Reverse Coding server from your terminal _(Windows / Linux / Mac / Google Colab)_.
- Select a problem, provide input, and the server returns expected output.
- Implement the same logic in CodeChef code editor,_(as per the input format specified in CodeChef)_ and submit your solutions.
</div>

---

# §0 Before You Begin

- Ensure you have a working terminal _(if not you can use google colab we set up)_ and internet connection.
- Join the [WhatsApp grp](https://chat.whatsapp.com/EqHI2p2ZPQP7fcYP56qwpH) for querries. We'll do dry run of the server login on *11^th^ Dec*.
- Login to your codechef accountc and be ready the contest group.

---

# §1 Windows Users

## Windows Quick Connect (Telnet)

1. Open Command Prompt _as Administrator_.
2. Enable Telnet:

   ```bash
   dism /online /Enable-Feature /FeatureName:TelnetClient
   ```
3. Verify by typing:
    ```bash
    telnet
    ```
4. Connect to the server:
    ```cmd
    open <ip> <port>
    ```
    Replace ```<ip>``` and ```<port>``` with the values provided in the contest.
    ```bash
    :: Example 
    open 157.0.1.1 6060
    ```
---
# §2  Linux Users

## Linux quick connect (Netcat)

1. Check if nc is installed:
   ```bash
   nc -h
   ```
2. If not installed, install it:
    * Debian / Ubuntu:
    ```bash
    sudo apt update
    sudo apt install netcat
    ```
    * Arch
    ```bash
    sudo pacman-S openbsd-netcat
    ```
3. Connect:
    ```bash
    nc -v <ip> <port>
    ```
    Replace ```<ip>``` and ```<port>``` with the values provided in the contest.
    ```bash
    # Example 
    nc -v 157.0.1.1 6060
    ```
---

# §3 Mac Users
Recent macOS versions ship with nc. If you face terminal permission or networking restrictions, use the Colab notebook (link below).

---

# §4 Google Colab
If you guys are not able to connect via the any of the above ways, try using Google Colab which provides a browser-based terminal interface. Open the link and follow the instructions in it.
[<center>Colab Link</center>](https://colab.research.google.com/drive/1XIR3BU9dS0_0vzAbKB47ISaDSD4i0o0J?usp=sharing)

---

# Server Interface
 
1. After connecting, you interface may look like this
```bash
Connection to 35.192.44.62 6060 port [tcp/http-alt] succeeded!
RC session started!
Enter question number: (1 to 2):
█
```
2. Select a question number to see input/output format.
```bash
Connection to 35.192.44.62 6060 port [tcp/http-alt] succeeded!
RC session started!
Enter question number: (1 to 2):
1
Entered problem 1
Enter any number of integers with only space between (1e9 > |a[i]|).
█
```
3. Provide input to receive the corresponding output sample from the server. _(Here the `1 2 3` is the input and `6` in the next line is the output.)_
```bash
Connection to 35.192.44.62 6060 port [tcp/http-alt] succeeded!
RC session started!
Enter question number: (1 to 2):
1
Entered problem 1
Enter any number of integers with only space between (1e9 > |a[i]|).
1 2 3
6
Enter any number of integers with only space between (1e9 > |a[i]|).
█
```
4. Deduce equivalent logic by giving multiple inputs and seeing their output. Start coding the logic as per the CodeChef input format in CodeChef code editor.
5. Type `-1` to return to the main menu.


---
