import re
import textwrap

with open('frontend/app.py', 'r', encoding='utf-8') as f:
    content = f.read()

def dedent_match(m):
    prefix = m.group(1)
    quote = m.group(2)
    inner = m.group(3)
    dedented = textwrap.dedent(inner)
    return f'st.markdown({prefix}{quote}{dedented}{quote}, unsafe_allow_html=True)'

pattern = re.compile(r'st\.markdown\(\s*([fF]?)([\'\"\`]{3})(.*?)([\'\"\`]{3})\s*,\s*unsafe_allow_html=True\s*\)', re.DOTALL)
new_content = pattern.sub(dedent_match, content)

# Also fix the one-liners that were matched incorrectly if any, but dotall handles it well
# Or just replace st.markdown with st.html
new_content = new_content.replace('st.markdown("<br>", unsafe_allow_html=True)', 'st.html("<br>")')

with open('frontend/app.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Fixed indentation for st.markdown HTML blocks')
