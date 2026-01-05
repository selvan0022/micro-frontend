# Design Patterns & Best Practices

## Architectural Patterns Used

### 1. Micro Front-End Architecture (MFE)

**Pattern**: Module Federation with Webpack 5

**Benefits**:
- Independent development and deployment
- Team scalability
- Technology diversity (can use different React versions)
- Faster CI/CD pipelines

**Implementation**:
- Shell application as host
- Remote modules for features
- Shared dependencies (React, utilities)
- Runtime module loading

**When to use**: Large teams, multiple features, independent release cycles

---

### 2. Microservices Backend

**Pattern**: Service-Oriented Architecture (SOA)

**Benefits**:
- Independent scaling
- Technology flexibility (Java + Python)
- Fault isolation
- Easier testing and deployment

**Services**:
- Java: Core business logic, grid operations, auth
- Python: Exports, integrations, lightweight operations

**Communication**: REST APIs, event-driven (optional: message queue)

**When to use**: Large systems, different technology requirements, independent scaling

---

### 3. Repository Pattern

**Purpose**: Abstract data access layer

```java
// Java Example
public interface GridDataRepository extends JpaRepository<GridData, UUID> {
  List<GridData> findByDepartment(String department);
  Page<GridData> findAll(Pageable pageable);
}

// Service uses repository (Dependency Injection)
@Service
public class GridDataService {
  @Autowired
  private GridDataRepository repository;
  
  public GridData getById(UUID id) {
    return repository.findById(id).orElseThrow();
  }
}
```

**Benefits**: Decouples business logic from data access

---

### 4. Dependency Injection (DI)

**Java (Spring)**:
```java
@Service
public class AuthService {
  private final UserRepository userRepository;
  private final PasswordEncoder passwordEncoder;
  
  // Constructor injection (preferred)
  public AuthService(UserRepository repo, PasswordEncoder encoder) {
    this.userRepository = repo;
    this.passwordEncoder = encoder;
  }
}
```

**Python (FastAPI)**:
```python
from fastapi import Depends

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users/{user_id}")
async def get_user(user_id: int, db: Session = Depends(get_db)):
    return db.query(User).filter(User.id == user_id).first()
```

**Benefits**: Testability, loose coupling, configuration flexibility

---

### 5. Strategy Pattern (Configuration-Driven Behavior)

**Example**: Authentication modes

```java
public interface AuthStrategy {
  User authenticate(String username, String password);
}

public class DatabaseAuthStrategy implements AuthStrategy {
  @Override
  public User authenticate(String username, String password) {
    // Query database
  }
}

public class JsonAuthStrategy implements AuthStrategy {
  @Override
  public User authenticate(String username, String password) {
    // Read from JSON config
  }
}

@Service
public class AuthService {
  private AuthStrategy strategy;
  
  public AuthService(AuthProperties props) {
    if ("database".equals(props.getMode())) {
      this.strategy = new DatabaseAuthStrategy();
    } else {
      this.strategy = new JsonAuthStrategy();
    }
  }
  
  public User authenticate(String username, String password) {
    return strategy.authenticate(username, password);
  }
}
```

**Benefits**: Flexible behavior changes without code modification

---

### 6. Factory Pattern

**Example**: Export service factory

```java
public interface ExportService {
  byte[] export(GridExportRequest request);
}

public class ExcelExportService implements ExportService { }
public class CsvExportService implements ExportService { }
public class PdfExportService implements ExportService { }
public class XmlExportService implements ExportService { }

public class ExportServiceFactory {
  public static ExportService getService(String format) {
    switch(format.toLowerCase()) {
      case "excel": return new ExcelExportService();
      case "csv": return new CsvExportService();
      case "pdf": return new PdfExportService();
      case "xml": return new XmlExportService();
      default: throw new IllegalArgumentException();
    }
  }
}

// Usage
ExportService service = ExportServiceFactory.getService(format);
byte[] data = service.export(request);
```

**Benefits**: Centralized object creation, easy to add new formats

---

### 7. Observer Pattern (Event-Driven)

**Example**: Grid data change notifications

```typescript
// Frontend custom events
window.addEventListener('grid:dataChanged', (event) => {
  const { gridId, data } = event.detail;
  // Update UI
});

// Emit event when data changes
const event = new CustomEvent('grid:dataChanged', {
  detail: { gridId: 'employee-grid', data: newData }
});
window.dispatchEvent(event);
```

**Backend pubsub** (optional):
```python
# Using Redis Pub/Sub or RabbitMQ
from fastapi import BackgroundTasks

@app.post("/grid/data")
async def update_grid_data(request: GridUpdateRequest, background_tasks: BackgroundTasks):
  # Update database
  # Publish event to message broker
  background_tasks.add_task(publish_event, "grid.updated", request.data)
```

**Benefits**: Loose coupling, scalability, real-time updates

---

### 8. Decorator Pattern (Cross-Cutting Concerns)

**Example**: Logging, validation, authentication

```java
// Java Aspect-Oriented Programming (AOP)
@Aspect
@Component
public class LoggingAspect {
  
  @Before("execution(public * com.enterprise.service.*.*(..))")
  public void logBefore(JoinPoint joinPoint) {
    log.info("Method: {}", joinPoint.getSignature());
  }
  
  @After("execution(public * com.enterprise.service.*.*(..))")
  public void logAfter(JoinPoint joinPoint) {
    log.info("Method completed: {}", joinPoint.getSignature());
  }
}

@Service
public class GridService {
  // Logging automatically applied by AOP
  public List<GridData> getData() { }
}
```

**Python decorators**:
```python
from functools import wraps

def require_auth(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # Check authentication
        if not is_authenticated():
            raise HTTPException(status_code=401)
        return await func(*args, **kwargs)
    return wrapper

@app.get("/api/grid/data")
@require_auth
async def get_grid_data():
    pass
```

**Benefits**: Separation of concerns, DRY principle

---

### 9. Template Method Pattern (Export Pipeline)

```python
from abc import ABC, abstractmethod

class ExportTemplate(ABC):
    def export(self, data, config):
        # Template method defines algorithm structure
        validated_data = self.validate(data)
        transformed_data = self.transform(validated_data)
        formatted_data = self.format(transformed_data)
        compressed_data = self.compress(formatted_data)
        return self.save(compressed_data)
    
    def validate(self, data):
        # Common validation logic
        pass
    
    @abstractmethod
    def transform(self, data):
        # Override in subclasses
        pass
    
    @abstractmethod
    def format(self, data):
        # Override in subclasses
        pass
    
    def compress(self, data):
        # Optional compression
        return data
    
    def save(self, data):
        # Common save logic
        pass

class ExcelExport(ExportTemplate):
    def transform(self, data):
        return self.dict_to_excel_rows(data)
    
    def format(self, data):
        return self.apply_excel_styling(data)
```

**Benefits**: Defines algorithm skeleton, subclasses fill in steps

---

### 10. Singleton Pattern (Configuration)

**Java**:
```java
@Configuration
public class AppConfig {
  
  @Bean
  public AppProperties appProperties() {
    return new AppProperties();
  }
}

// Injected wherever needed (Spring ensures single instance)
@Service
public class MyService {
  @Autowired
  private AppProperties config; // Same instance everywhere
}
```

**Python**:
```python
class Settings:
    db_url: str = "postgresql://..."
    jwt_secret: str = "secret"
    
    class Config:
        env_file = ".env"

settings = Settings()  # Create once, reuse everywhere
```

**Benefits**: Ensures single instance, thread-safe configuration

---

## Code Organization Patterns

### Feature-Based Organization (Preferred)

```
backend/java-services/
├── src/main/java/com/enterprise/
│   ├── auth/
│   │   ├── controller/
│   │   │   └── AuthController.java
│   │   ├── service/
│   │   │   └── AuthService.java
│   │   ├── repository/
│   │   │   └── UserRepository.java
│   │   ├── model/
│   │   │   ├── User.java
│   │   │   └── Role.java
│   │   └── dto/
│   │       ├── LoginRequest.java
│   │       └── LoginResponse.java
│   │
│   ├── grid/
│   │   ├── controller/
│   │   ├── service/
│   │   ├── repository/
│   │   ├── model/
│   │   └── dto/
│   │
│   └── shared/
│       ├── exception/
│       ├── util/
│       └── config/
```

**Benefits**:
- Organized by business domain
- Easy to locate related code
- Easier to scale team (one team per feature)

---

## REST API Design Patterns

### Resource-Oriented URLs

```
GET    /api/users                    # List users
POST   /api/users                    # Create user
GET    /api/users/{id}              # Get specific user
PUT    /api/users/{id}              # Update user
DELETE /api/users/{id}              # Delete user

GET    /api/users/{id}/roles        # Get user's roles
POST   /api/users/{id}/roles        # Assign role to user
DELETE /api/users/{id}/roles/{rid}  # Remove role from user
```

### Status Codes

```
200 OK                  - Successful GET, PUT, DELETE
201 Created            - Successful POST
204 No Content         - Successful DELETE with no response body
400 Bad Request        - Invalid input data
401 Unauthorized       - Missing/invalid auth
403 Forbidden          - Insufficient permissions
404 Not Found          - Resource not found
409 Conflict           - Duplicate resource
500 Internal Server Error - Server error
```

### Error Response Format

```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "Username is required",
    "details": {
      "field": "username",
      "value": ""
    }
  }
}
```

---

## Data Validation Patterns

### Frontend (React)

```typescript
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const schema = z.object({
  username: z.string().min(3).max(50),
  email: z.string().email(),
  password: z.string().min(8).regex(/[A-Z]/).regex(/[0-9]/)
});

function LoginForm() {
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(schema)
  });
  
  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <input {...register('username')} />
      {errors.username && <span>{errors.username.message}</span>}
    </form>
  );
}
```

### Backend (Java)

```java
public class UserDTO {
  @NotBlank(message = "Username is required")
  @Size(min = 3, max = 50)
  private String username;
  
  @Email
  @NotBlank
  private String email;
  
  @NotBlank
  @Size(min = 8)
  @Pattern(regexp = ".*[A-Z].*", message = "Must contain uppercase")
  private String password;
}

@RestController
public class UserController {
  @PostMapping("/users")
  public ResponseEntity<?> createUser(@Valid @RequestBody UserDTO dto) {
    // Validation happens automatically
  }
}
```

### Backend (Python)

```python
from pydantic import BaseModel, Field, EmailStr, validator

class UserSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    
    @validator('password')
    def password_validation(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Must contain uppercase')
        return v

@app.post("/users")
async def create_user(user: UserSchema):
    # Validation happens automatically
    pass
```

---

## Error Handling Patterns

### Custom Exception Hierarchy

```java
// Base exception
public class ApplicationException extends RuntimeException {
  private String code;
  private Map<String, Object> details;
  
  public ApplicationException(String code, String message) {
    super(message);
    this.code = code;
  }
}

// Specific exceptions
public class UserNotFoundException extends ApplicationException {
  public UserNotFoundException(UUID userId) {
    super("USER_NOT_FOUND", "User not found: " + userId);
  }
}

public class UnauthorizedException extends ApplicationException {
  public UnauthorizedException(String message) {
    super("UNAUTHORIZED", message);
  }
}

// Global exception handler
@RestControllerAdvice
public class GlobalExceptionHandler {
  
  @ExceptionHandler(ApplicationException.class)
  public ResponseEntity<?> handleApplicationException(ApplicationException ex) {
    return ResponseEntity
      .status(HttpStatus.BAD_REQUEST)
      .body(ErrorResponse.of(ex.getCode(), ex.getMessage()));
  }
}
```

---

## Caching Patterns

### Application-Level Caching

```java
@Service
public class GridDataService {
  
  @Cacheable(value = "gridData", key = "#id")
  public GridData getById(UUID id) {
    return repository.findById(id).orElseThrow();
  }
  
  @CachePut(value = "gridData", key = "#result.id")
  public GridData save(GridData data) {
    return repository.save(data);
  }
  
  @CacheEvict(value = "gridData", key = "#id")
  public void delete(UUID id) {
    repository.deleteById(id);
  }
}
```

### Configuration Caching with TTL

```python
from functools import lru_cache
from datetime import datetime, timedelta

class ConfigCache:
    def __init__(self, ttl_minutes=5):
        self.ttl = timedelta(minutes=ttl_minutes)
        self.cache = {}
        self.timestamps = {}
    
    def get(self, key):
        if key in self.cache:
            if datetime.now() - self.timestamps[key] < self.ttl:
                return self.cache[key]
            else:
                del self.cache[key]
        
        # Fetch from database
        value = self.fetch_from_db(key)
        self.cache[key] = value
        self.timestamps[key] = datetime.now()
        return value
    
    def fetch_from_db(self, key):
        # Load from database
        pass

config_cache = ConfigCache()
value = config_cache.get('feature_flags')
```

---

## Testing Patterns

### Unit Testing

```java
@ExtendWith(MockitoExtension.class)
public class AuthServiceTest {
  
  @Mock
  private UserRepository userRepository;
  
  @InjectMocks
  private AuthService authService;
  
  @Test
  void testAuthenticateSuccess() {
    User mockUser = new User("john", "john@example.com");
    when(userRepository.findByUsername("john"))
      .thenReturn(Optional.of(mockUser));
    
    User result = authService.authenticate("john", "password");
    
    assertNotNull(result);
    assertEquals("john", result.getUsername());
  }
}
```

### Integration Testing

```java
@SpringBootTest
@Testcontainers
public class GridDataRepositoryTest {
  
  @Container
  static PostgreSQLContainer<?> postgres = 
    new PostgreSQLContainer<>("postgres:12");
  
  @Autowired
  private GridDataRepository repository;
  
  @Test
  void testFindByDepartment() {
    repository.save(new GridData("IT", ...));
    
    List<GridData> results = repository.findByDepartment("IT");
    
    assertEquals(1, results.size());
  }
}
```

---

## Security Patterns

### CSRF Protection

```java
@Configuration
public class SecurityConfig {
  @Bean
  public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
    http
      .csrf().csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
      .and()
      .authorizeRequests()
        .antMatchers("/public/**").permitAll()
        .anyRequest().authenticated();
    
    return http.build();
  }
}
```

### Rate Limiting

```java
@Component
public class RateLimitInterceptor implements HandlerInterceptor {
  private final RateLimiter limiter = RateLimiter.create(100.0); // 100 requests/sec
  
  @Override
  public boolean preHandle(HttpServletRequest request, ...) {
    if (!limiter.tryAcquire()) {
      throw new TooManyRequestsException();
    }
    return true;
  }
}
```

---

## Performance Patterns

### Pagination

```java
@GetMapping("/grid/data")
public Page<GridData> getGridData(
  @RequestParam(defaultValue = "0") int page,
  @RequestParam(defaultValue = "50") int size
) {
  Pageable pageable = PageRequest.of(page, size, Sort.by("id"));
  return gridDataService.getAll(pageable);
}
```

### Lazy Loading

```typescript
const GridComponent = lazy(() => import('./Grid'));

<Suspense fallback={<LoadingSpinner />}>
  <GridComponent />
</Suspense>
```

### Batch Operations

```python
@app.post("/grid/data/batch")
async def batch_import(items: List[GridData]):
    with db.batch_mode():
        for item in items:
            db.add(item)
        db.commit()
```

---

## Summary Table

| Pattern | Purpose | Use Case |
|---------|---------|----------|
| MFE | Modular UI | Large frontend apps |
| Microservices | Independent services | Distributed systems |
| Repository | Data abstraction | Any persistent storage |
| DI | Loose coupling | Enterprise applications |
| Strategy | Pluggable behavior | Config-driven systems |
| Factory | Object creation | Multiple implementations |
| Observer | Event handling | Real-time updates |
| Decorator | Cross-cutting concerns | Logging, auth, validation |
| Template Method | Algorithm skeleton | Export pipeline |
| Singleton | Single instance | Configuration, services |
