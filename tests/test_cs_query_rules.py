from retrieval.cs_query_rules import preprocess_cs_query


def test_preprocess_cs_query_keeps_gift_certificate_distinct_from_gifticon() -> None:
    query = "문화상품권을 안 받아준다고 하는데 뭐라고 안내해야 해?"

    assert preprocess_cs_query(query) == query


def test_preprocess_cs_query_corrects_gifticon_typo() -> None:
    query = "기프티곤 오류가 나서 주문이 안 된대"

    assert preprocess_cs_query(query) == "기프티콘 오류가 나서 주문이 안 된대"
