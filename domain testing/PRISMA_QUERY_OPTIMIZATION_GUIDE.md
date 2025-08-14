# Prisma Query Optimization Guide

## Introduction
This guide provides best practices for querying the optimized Purchase Management schema efficiently.

## Index Usage Patterns

### 1. Always Filter by Organization
```typescript
// ✅ Good - Uses organizationId index
const vendors = await prisma.vendor.findMany({
  where: {
    organizationId: "org_123",
    status: "ACTIVE"
  }
});

// ❌ Bad - Full table scan
const vendors = await prisma.vendor.findMany({
  where: {
    status: "ACTIVE"
  }
});
```

### 2. Utilize Composite Indexes
```typescript
// ✅ Good - Uses composite index [organizationId, status]
const activeVendors = await prisma.vendor.findMany({
  where: {
    organizationId: "org_123",
    status: "ACTIVE"
  }
});

// ✅ Good - Uses composite index [vendorId, status]
const activeOrders = await prisma.purchaseOrder.findMany({
  where: {
    vendorId: "vendor_123",
    status: "APPROVED"
  }
});
```

### 3. Date Range Queries
```typescript
// ✅ Good - Uses date indexes
const recentOrders = await prisma.purchaseOrder.findMany({
  where: {
    organizationId: "org_123",
    poDate: {
      gte: new Date('2024-01-01'),
      lte: new Date('2024-12-31')
    },
    status: "APPROVED"
  }
});
```

### 4. Full-Text Search Usage
```typescript
// ✅ Good - Uses full-text search index
const vendors = await prisma.vendor.findMany({
  where: {
    organizationId: "org_123",
    vendorName: {
      search: "electronics supplier"
    }
  }
});

// ✅ Good - Item search with full-text
const items = await prisma.item.findMany({
  where: {
    organizationId: "org_123",
    OR: [
      { itemName: { search: "laptop computer" } },
      { description: { search: "laptop computer" } }
    ]
  }
});
```

## Efficient Query Patterns

### 1. Select Only Required Fields
```typescript
// ✅ Good - Select specific fields
const vendors = await prisma.vendor.findMany({
  select: {
    id: true,
    vendorCode: true,
    vendorName: true,
    status: true
  },
  where: {
    organizationId: "org_123",
    status: "ACTIVE"
  }
});

// ❌ Bad - Selects all fields
const vendors = await prisma.vendor.findMany({
  where: {
    organizationId: "org_123",
    status: "ACTIVE"
  }
});
```

### 2. Efficient Pagination
```typescript
// ✅ Good - Cursor-based pagination
const orders = await prisma.purchaseOrder.findMany({
  take: 50,
  cursor: lastOrderId ? { id: lastOrderId } : undefined,
  skip: lastOrderId ? 1 : 0,
  where: {
    organizationId: "org_123",
    status: "APPROVED"
  },
  orderBy: {
    poDate: 'desc'
  }
});

// ✅ Alternative - Offset pagination for small datasets
const orders = await prisma.purchaseOrder.findMany({
  take: 50,
  skip: page * 50,
  where: {
    organizationId: "org_123",
    status: "APPROVED"
  },
  orderBy: {
    poDate: 'desc'
  }
});
```

### 3. Efficient Joins with Include
```typescript
// ✅ Good - Select specific related fields
const orders = await prisma.purchaseOrder.findMany({
  select: {
    id: true,
    poNumber: true,
    poDate: true,
    grandTotal: true,
    status: true,
    vendor: {
      select: {
        vendorCode: true,
        vendorName: true
      }
    },
    lines: {
      select: {
        lineNo: true,
        quantityOrdered: true,
        unitPrice: true,
        item: {
          select: {
            sku: true,
            itemName: true
          }
        }
      }
    }
  },
  where: {
    organizationId: "org_123",
    status: "APPROVED"
  }
});
```

### 4. Aggregation Queries
```typescript
// ✅ Good - Efficient aggregation with groupBy
const vendorStats = await prisma.purchaseOrder.groupBy({
  by: ['vendorId'],
  where: {
    organizationId: "org_123",
    status: "APPROVED",
    poDate: {
      gte: new Date('2024-01-01'),
      lte: new Date('2024-12-31')
    }
  },
  _sum: {
    grandTotal: true
  },
  _count: {
    id: true
  }
});
```

## Performance Anti-Patterns to Avoid

### 1. Avoid N+1 Queries
```typescript
// ❌ Bad - N+1 query problem
const orders = await prisma.purchaseOrder.findMany({
  where: { organizationId: "org_123" }
});

for (const order of orders) {
  const vendor = await prisma.vendor.findUnique({
    where: { id: order.vendorId }
  });
  // Process vendor...
}

// ✅ Good - Single query with include
const orders = await prisma.purchaseOrder.findMany({
  include: {
    vendor: true
  },
  where: { organizationId: "org_123" }
});
```

### 2. Avoid Unindexed Filters
```typescript
// ❌ Bad - No index on email
const employees = await prisma.employee.findMany({
  where: {
    email: { contains: "@company.com" }
  }
});

// ✅ Good - Use indexed fields
const employees = await prisma.employee.findMany({
  where: {
    organizationId: "org_123",
    status: "ACTIVE",
    departmentId: "dept_123"
  }
});
```

### 3. Avoid Large Unfiltered Queries
```typescript
// ❌ Bad - Potentially huge result set
const allItems = await prisma.item.findMany();

// ✅ Good - Always filter by organization and status
const items = await prisma.item.findMany({
  where: {
    organizationId: "org_123",
    status: "ACTIVE"
  },
  take: 100
});
```

## Monitoring and Debugging

### 1. Enable Query Logging
```typescript
const prisma = new PrismaClient({
  log: [
    {
      emit: 'event',
      level: 'query',
    },
  ],
});

prisma.$on('query', (e) => {
  console.log('Query: ' + e.query);
  console.log('Duration: ' + e.duration + 'ms');
});
```

### 2. Use Database Query Analyzer
```sql
-- PostgreSQL - Analyze query performance
EXPLAIN ANALYZE SELECT * FROM vendors 
WHERE organization_id = 'org_123' AND status = 'ACTIVE';

-- Check index usage
SELECT schemaname, tablename, attname, n_distinct, correlation 
FROM pg_stats 
WHERE tablename = 'vendors';
```

### 3. Monitor Slow Queries
```typescript
// Add query timing middleware
const prisma = new PrismaClient().$extends({
  query: {
    $allOperations({ operation, model, args, query }) {
      const start = Date.now();
      const result = query(args);
      const end = Date.now();
      
      if (end - start > 1000) { // Log queries > 1 second
        console.warn(`Slow query: ${model}.${operation} took ${end - start}ms`);
      }
      
      return result;
    },
  },
});
```

## Caching Strategies

### 1. Application-Level Caching
```typescript
import { Redis } from 'ioredis';
const redis = new Redis(process.env.REDIS_URL);

// Cache frequently accessed master data
async function getCachedVendors(organizationId: string) {
  const cacheKey = `vendors:${organizationId}:active`;
  
  let vendors = await redis.get(cacheKey);
  if (!vendors) {
    vendors = await prisma.vendor.findMany({
      where: {
        organizationId,
        status: "ACTIVE"
      },
      select: {
        id: true,
        vendorCode: true,
        vendorName: true
      }
    });
    
    await redis.setex(cacheKey, 300, JSON.stringify(vendors)); // 5 min cache
  }
  
  return JSON.parse(vendors);
}
```

### 2. Database-Level Optimizations
```sql
-- Create materialized views for complex aggregations
CREATE MATERIALIZED VIEW vendor_purchase_summary AS
SELECT 
    v.id,
    v.vendor_name,
    COUNT(po.id) as total_orders,
    SUM(po.grand_total) as total_amount,
    AVG(po.grand_total) as avg_order_value
FROM vendors v
LEFT JOIN purchase_orders po ON v.id = po.vendor_id
WHERE po.status = 'APPROVED'
GROUP BY v.id, v.vendor_name;

-- Refresh periodically
REFRESH MATERIALIZED VIEW vendor_purchase_summary;
```

## Best Practices Summary

1. **Always filter by `organizationId`** for multi-tenant queries
2. **Use composite indexes** for common filter combinations
3. **Leverage full-text search** for name and description searches
4. **Select only required fields** to reduce data transfer
5. **Use cursor-based pagination** for large datasets
6. **Include related data** in single queries to avoid N+1 problems
7. **Monitor query performance** and optimize slow queries
8. **Cache frequently accessed master data**
9. **Use database constraints** and indexes for data integrity
10. **Regularly analyze and maintain** database statistics

By following these patterns, you'll achieve optimal performance with the optimized Prisma schema.
