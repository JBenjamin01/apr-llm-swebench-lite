# Sensibilidad al formato de edición (E1/E2 fuera de línea; revisión B-M2)

```
== llama8 test50
estricto   n=50 E1=14 E2=4 causas={'no_blocks': 28, 'search_not_found': 8, 'ok': 4, 'truncated_output': 8, 'empty_diff': 2}
tolerante  n=50 E1=45 E2=23 causas={'search_not_found': 20, 'ok': 23, 'truncated_output': 4, 'empty_diff': 1, 'overlap': 1, 'no_blocks': 1}
== llama8 dev (15 válidas)
estricto   n=15 E1=2 E2=1 causas={'no_blocks': 12, 'truncated_output': 1, 'ok': 1, 'search_not_found': 1}
tolerante  n=15 E1=14 E2=9 causas={'search_not_found': 5, 'ok': 9, 'truncated_output': 1}
== qwen7 test50
estricto   n=50 E1=43 E2=26 causas={'search_not_found': 13, 'ok': 26, 'search_ambiguous': 1, 'empty_diff': 2, 'truncated_output': 7, 'overlap': 1}
tolerante  n=50 E1=44 E2=27 causas={'search_not_found': 13, 'ok': 27, 'search_ambiguous': 1, 'empty_diff': 2, 'truncated_output': 6, 'overlap': 1}
== qwen7 dev (15 válidas)
estricto   n=15 E1=13 E2=11 causas={'ok': 11, 'no_blocks': 1, 'search_not_found': 2, 'truncated_output': 1}
tolerante  n=15 E1=13 E2=11 causas={'ok': 11, 'no_blocks': 1, 'search_not_found': 2, 'truncated_output': 1}
== qwen14 test50
estricto   n=50 E1=45 E2=31 causas={'ok': 31, 'search_not_found': 10, 'search_ambiguous': 1, 'no_blocks': 3, 'truncated_output': 2, 'overlap': 1, 'wrong_path': 1, 'empty_diff': 1}
tolerante  n=50 E1=49 E2=34 causas={'ok': 34, 'search_not_found': 11, 'search_ambiguous': 1, 'truncated_output': 1, 'overlap': 1, 'wrong_path': 1, 'empty_diff': 1}
== qwen14 dev (15 válidas)
estricto   n=15 E1=13 E2=7 causas={'search_not_found': 5, 'ok': 7, 'empty_diff': 1, 'no_blocks': 2}
tolerante  n=15 E1=15 E2=9 causas={'search_not_found': 5, 'ok': 9, 'empty_diff': 1}
```
