# Database Design & ER Diagram

All domain entities are normalized with foreign keys, unique constraints, indexes, and timestamps.

```mermaid
erDiagram
  State ||--o{ District : contains
  District ||--o{ Mandal : contains
  Mandal ||--o{ Village : contains
  Household ||--o{ FamilyMember : has
  Household ||--o| RationCard : linked_to
  Household ||--o| Beneficiary : represented_by
  FairPriceShop ||--o{ Beneficiary : serves
  Warehouse ||--o{ WarehouseInventory : stores
  FairPriceShop ||--o{ ShopInventory : stocks
  Warehouse ||--o{ StockRequest : fulfills
  FairPriceShop ||--o{ StockRequest : requests
  Beneficiary ||--o{ MonthlyEntitlement : receives
  MonthlyEntitlement ||--o{ EntitlementItem : contains
  Beneficiary ||--o{ Distribution : claims
  Distribution ||--o{ DistributionItem : includes
  Beneficiary ||--o{ Grievance : submits
  FairPriceShop ||--o{ Inspection : undergoes
```
