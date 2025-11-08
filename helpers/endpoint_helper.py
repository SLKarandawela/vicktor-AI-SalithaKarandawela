def order_data(qs, ordering_param: str | None):
    if not ordering_param:
        return qs.order_by("-created_at")
    fields = [f.strip().replace("publicationDate", "publication_date") for f in ordering_param.split(",") if f.strip()]
    allowed = {"name","author","publisher","publication_date","isbn","created_at","updated_at"}
    cleaned = []
    for f in fields:
        field = f[1:] if f.startswith("-") else f
        if field in allowed:
            cleaned.append(f)
    return qs.order_by(*cleaned) if cleaned else qs

def paginate_data(request, qs):
    try:
        page_num = max(1, int(request.GET.get("page[number]", "1")))
    except ValueError:
        page_num = 1
    try:
        page_size = min(100, max(1, int(request.GET.get("page[size]", "25"))))
    except ValueError:
        page_size = 25
    total = qs.count()
    start = (page_num - 1) * page_size
    end = start + page_size
    meta = {
        "number": page_num,
        "size": page_size,
        "totalItems": total,
        "totalPages": (total + page_size - 1) // page_size
    }
    return qs[start:end], meta