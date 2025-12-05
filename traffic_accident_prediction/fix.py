content = open('src/evaluation.py', 'r', encoding='big5').read()
content = content.replace("self.class_names = ['??', '??', '???']", "self.class_names = ['??', '???']")
open('src/evaluation.py', 'w', encoding='utf-8').write(content)
print('Fixed!')
