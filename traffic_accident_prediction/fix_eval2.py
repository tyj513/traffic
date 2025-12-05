# -*- coding: utf-8 -*-
with open('src/evaluation.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace default class names
if "self.class_names = ['死亡', '受傷', '未受傷']" in content:
    content = content.replace(
        "self.class_names = ['死亡', '受傷', '未受傷']",
        "self.class_names = ['受傷', '未受傷']"
    )
    print("Replaced 3-class default with 2-class")
elif "self.class_names = ['受傷', '未受傷']" in content:
    print("Already has 2 classes")
else:
    print("Pattern not found!")

with open('src/evaluation.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done!")
