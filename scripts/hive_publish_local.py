import importlib.util
spec = importlib.util.spec_from_file_location('hivedesk', '/home/chino/thesignal/scripts/hive-desk.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
print('published:', m.github_push())
