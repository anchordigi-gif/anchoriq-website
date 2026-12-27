"""Single source for the Privacy draft (the Terms page, Terms.dc.html, is now edited directly): writes the section paragraphs into the pages (keeping the
existing markup and styles) and the same text to legal/*.md for review. Fields in [BRACKETS] are unconfirmed."""
import re, os, html

BANNER = 'Draft for legal review. This text is not yet in force. Items in [square brackets] are still to be confirmed.'

PRIVACY = {
    'intro': 'How Anchor Digital handles personal information on the AnchorIQ website.',
    's1': ['The AnchorIQ website at anchoriq.io is run by [COMPANY LEGAL NAME], trading as Anchor Digital ("we"), registered at [REGISTERED ADDRESS] under [REGISTRATION NUMBER].',
           'Contact us about privacy at hello@anchordigi.com or on +971 50 907 8947.'],
    's2': ['When you book a demo or join the 7-day trial waitlist, we collect what you enter: your name, work email, company and industry, and, if you choose, your team size, main reporting challenge and a message. We also record which of the two forms you used, the page you sent it from and the time.',
           'When you open a page, our web server records your network address, the time, the page requested and whether it loaded. We use this only to keep the website secure and working.',
           'The website sets no cookies and runs no analytics, advertising or tracking tags. Its fonts and scripts are served from our own server, so opening a page does not send your details to other companies.'],
    's3': ['We use the details you send only to reply to you, arrange a walkthrough, prepare a proposal or tell you when the trial opens.',
           'We use your network address for a few minutes to stop repeated or automated submissions. It is not stored with your request.',
           'When a request is saved, we receive an email with its details so that we can reply. You do not receive automatic emails from the website.',
           'We do not sell personal information or use it for advertising.'],
    's4': ['The AnchorIQ platform is not yet available to customers. How it handles customer data will be set out in the customer agreement, and in this section, before it is. [CONFIRM: the data processing terms offered to customers.]'],
    's5': ['The website, the details you send through its forms and the server request logs are stored on a virtual private server that we rent from Hostinger, in its data centre in Mumbai, India. Hostinger provides the server and does not use the data for its own purposes. [CONFIRM: Hostinger contracting entity and its data processing terms.]',
           'The notification email about your request is sent and stored through our existing email service, Hostinger Email. [CONFIRM: Hostinger Email data location and terms.]',
           'Only our owner can read form submissions. We do not share your details with anyone else unless the law requires it.',
           '[CONFIRM: the legal basis for storing personal data in India for visitors outside India, including the UAE.]'],
    's6': ['Demo requests and waitlist signups are deleted 12 months after you send them, or sooner if you ask. The notification emails in our mailbox are deleted on the same schedule. [CONFIRM: mailbox deletion is done by hand or by a mail rule.]',
           'Server request logs are deleted after 14 days.',
           'Deletion runs automatically every day.'],
    's7': ['You can ask us to show you, correct or delete the personal information we hold about you by writing to hello@anchordigi.com. We will reply within [RESPONSE TIME].',
           '[CONFIRM: the data protection laws that apply to us and to our visitors, and any further rights they give.]'],
    's8': ['If we change this policy, we will update this page and the effective date below.',
           'Effective date: [EFFECTIVE DATE].'],
}

def apply(page, data):
    s = open(page).read()
    s, n = re.subn(r'(<p[^>]*>)Draft for legal review\.[^<]*</p>', lambda m: m.group(1) + html.escape(BANNER, quote=False) + '</p>', s)
    assert n == 1, page
    for sid, paras in data.items():
        if sid == 'intro':
            continue
        m = re.search(rf'(<article id="{sid}"[^>]*>.*?</h2>)(.*?)(</article>)', s, re.S)
        ptag = re.search(r'<p[^>]*>', m.group(2)).group(0)
        body = ''.join(ptag + html.escape(p, quote=False) + '</p>' for p in paras)
        s = s[:m.start(2)] + body + s[m.end(2):]
    if data.get('intro'):
        s, n = re.subn(r'How Anchor Digital handles personal information on the AnchorIQ website[^<]*', data['intro'], s)
        assert n >= 1
    open(page, 'w').write(s)

def markdown(title, page, data):
    s = open(page).read()
    out = [f'# {title} (draft)', '', f'_{BANNER}_', '']
    if data.get('intro'):
        out += [data['intro'], '']
    for sid, paras in data.items():
        if sid == 'intro':
            continue
        h = re.sub(r'<[^>]+>', '', re.search(rf'<article id="{sid}"[^>]*>.*?<h2[^>]*>(.*?)</h2>', s, re.S).group(1))
        out += [f'## {h[:2]}. {h[2:]}', ''] + [p + '\n' for p in paras]
    return '\n'.join(out)

def where(p):
    return p if os.path.exists(p) else f'legal/drafts/{p}'   # unpublished drafts live in legal/drafts/

if __name__ == '__main__':
    apply(where('Privacy.dc.html'), PRIVACY)
    os.makedirs('legal', exist_ok=True)
    open('legal/privacy-draft.md', 'w').write(markdown('Privacy Policy', where('Privacy.dc.html'), PRIVACY))
    fields = sorted(set(re.findall(r'\[[A-Z][A-Z ]+\]|\[CONFIRM:[^\]]+\]', ' '.join(p for d in (PRIVACY,) for k, v in d.items() if k != 'intro' for p in v))))
    print('\n'.join(fields))
