import sys
sys.path.insert(0, "src")
from search import split_query

print(split_query('financial aid "campus tours" parking'))
print(split_query('"state of georgia" tuition'))
print(split_query('no quotes here'))
print(split_query('lone "quote here'))