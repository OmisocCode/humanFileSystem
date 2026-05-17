import chromadb
from config import CHROMA_PATH

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(
    name='filerank',
    metadata={'hnsw:space': 'cosine'}
)


def add_file(file_id: str, embedding: list, name: str, path: str, description: str, position: str, tags: list = None):
    tags_str = ','.join(t.strip().lower() for t in (tags or []) if t and t.strip())
    collection.add(
        ids=[file_id],
        embeddings=[embedding],
        metadatas=[{
            'name': name,
            'path': path,
            'description': description,
            'position': position,
            'tags': tags_str
        }]
    )


def query_files(embedding: list, n_results: int = 5, filter_tags: list = None) -> list[dict]:
    count = collection.count()
    if count == 0:
        return []
    effective_n = min(n_results, count)

    where_filter = None
    if filter_tags:
        if len(filter_tags) == 1:
            where_filter = {'tags': {'$contains': filter_tags[0].lower()}}
        else:
            where_filter = {
                '$or': [{'tags': {'$contains': t.lower()}} for t in filter_tags]
            }

    results = collection.query(
        query_embeddings=[embedding],
        n_results=effective_n,
        where=where_filter
    )
    ids = results.get('ids', [[]])[0]
    metadatas = results.get('metadatas', [[]])[0]
    distances = results.get('distances', [[]])[0]
    output = []
    for i in range(len(ids)):
        meta = metadatas[i]
        score = round(1 - distances[i], 4)
        tags_list = [t for t in meta.get('tags', '').split(',') if t]
        output.append({
            'id': ids[i],
            'name': meta.get('name'),
            'path': meta.get('path'),
            'description': meta.get('description'),
            'position': meta.get('position'),
            'tags': tags_list,
            'score': score
        })
    return output


def get_all_files() -> list[dict]:
    if collection.count() == 0:
        return []
    results = collection.get()
    ids = results.get('ids', [])
    metadatas = results.get('metadatas', [])
    output = []
    for i in range(len(ids)):
        meta = metadatas[i]
        tags_list = [t for t in meta.get('tags', '').split(',') if t]
        output.append({
            'id': ids[i],
            'name': meta.get('name'),
            'path': meta.get('path'),
            'description': meta.get('description'),
            'position': meta.get('position'),
            'tags': tags_list
        })
    return output


def delete_file(file_id: str):
    collection.delete(ids=[file_id])


def update_description(file_id: str, new_embedding: list, new_description: str):
    existing = collection.get(ids=[file_id])
    existing_ids = existing.get('ids', [])
    if not existing_ids:
        raise ValueError(f"file_id '{file_id}' not found")
    meta = existing.get('metadatas', [{}])[0]
    name = meta.get('name')
    path = meta.get('path')
    position = meta.get('position')
    tags_str = meta.get('tags', '')
    collection.delete(ids=[file_id])
    collection.add(
        ids=[file_id],
        embeddings=[new_embedding],
        metadatas=[{
            'name': name,
            'path': path,
            'description': new_description,
            'position': position,
            'tags': tags_str
        }]
    )
