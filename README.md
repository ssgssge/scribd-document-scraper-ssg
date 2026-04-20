# Simple Scribd Document Scraper

이 스크립트는 Scribd 문서의 페이지를 이미지로 가져와 PDF로 저장합니다.

## 페이지 범위 설정

`scrape.py` 파일의 `page_ranges` 변수에서 처리할 페이지 범위를 조정할 수 있습니다.

예시:
```python
page_ranges = [(1, 81), (144, 117), (366, 375)]
```

각 튜플은 포함 범위를 의미하며, 원하는 페이지 범위를 자유롭게 변경해서 사용하면 됩니다.
