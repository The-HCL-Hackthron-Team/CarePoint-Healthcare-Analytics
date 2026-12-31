# ER diagram

```mermaid
erDiagram
  departments ||--o{ doctors : has
  patients ||--o{ appointments : books
  doctors ||--o{ appointments : attends
  patients ||--o{ prescriptions : receives
  patients ||--o{ lab_tests : takes
  patients ||--o{ admissions : has
  patients ||--o{ billing : billed
  billing ||--o{ payments : paid_by
```
