## OOP + how to write readable C++

**Readability convention used in every snippet from here on.** We put `using namespace std;` at the top and drop the `std::` prefix, so `std::vector<std::shared_ptr<Spot>>` becomes the much calmer `vector<SpotPtr>`. We also add short type aliases like `using SpotPtr = shared_ptr<Spot>;`. This is fine for interviews and small programs. (In large production headers you'd avoid `using namespace std;` to prevent name clashes — say that if asked, then keep writing the clean version.)

```
#include <bits/stdc++.h>   // one include for interviews (pulls in the whole STL)
using namespace std;      // so we can write vector, string, shared_ptr directly

using Money = int;        // an alias makes intent obvious and code shorter
using ID    = string;
```

### The four pillars — one sentence + one picture each

#### 1. Encapsulation — hide the data, expose behaviour

Keep fields `private`; let the outside world touch them only through methods that protect the rules (invariants).

```
class BankAccount {
    double balance = 0;                 // private by default in a class
public:
    void deposit(double amt) {
        if (amt <= 0) throw invalid_argument("amount must be positive");
        balance += amt;                 // the rule lives in ONE place
    }
    double getBalance() const { return balance; }   // read-only window
};
```

#### 2. Abstraction — describe *what*, hide *how*

An abstract class with pure virtual methods is C++'s "interface". Callers depend on the promise, not the implementation.

```
class PaymentMethod {                    // the "interface"
public:
    virtual bool pay(double amount) = 0; // = 0 means "no body here, subclasses must define it"
    virtual ~PaymentMethod() = default;  // ALWAYS a virtual destructor on a base class
};
```

#### 3. Inheritance — "is-a" reuse

```
class Vehicle {
protected:
    string plate;
public:
    Vehicle(string p) : plate(move(p)) {}
    virtual int spotsNeeded() const = 0;
    virtual ~Vehicle() = default;
};
class Car : public Vehicle {             // a Car IS-A Vehicle
public:
    Car(string p) : Vehicle(move(p)) {}
    int spotsNeeded() const override { return 1; }
};
```

#### 4. Polymorphism — one call, many behaviours

```
void charge(PaymentMethod& pm, double amt) {  // works for card, UPI, wallet...
    pm.pay(amt);                               // the RIGHT pay() runs at runtime
}
```

### Smart pointers, explained simply (this is where freshers get lost)

| Use | When | Plain-English meaning |
| --- | --- | --- |
| `unique_ptr<T>` | One owner | "I alone own this; when I die, it dies." Factories return these. |
| `shared_ptr<T>` | Many owners | "Several objects point to this; it lives until the last one lets go." Use in object graphs (a Spot referenced by a Floor *and* a Ticket). |
| plain `T` / `T&` | Value / borrow | Small value types (a `Card`), or a non-owning reference passed to a function. |

**Interview line that sounds senior:** "I'll use `shared_ptr` where an object is referenced from multiple places, and `unique_ptr` for clear single ownership — that way I never leak memory or dangle." To keep code readable, alias them: `using SpotPtr = shared_ptr<Spot>;`.

PHASE 2

## Class relationships & UML (read the diagrams)

LLD is mostly deciding **how classes relate**. There are only five relationships. Learn the picture and the one-line meaning; Phase 5 turns each into code.

| Relationship | Meaning | UML symbol | Lifetime rule |
| --- | --- | --- | --- |
| **Inheritance** | "is-a" | hollow triangle ──▷ | — |
| **Composition** | "owns-a" (strong) | filled diamond ◆── | part dies with the whole |
| **Aggregation** | "has-a" (weak) | hollow diamond ◇── | part can outlive the whole |
| **Association** | "uses / knows" | plain line ─── | independent |
| **Dependency** | "uses briefly" (a param) | dashed arrow ⇢ | transient |

#### Reading a UML class box

Every box has three floors: **name**, **attributes** (data, prefixed `-` private / `+` public), and **methods** (behaviour). Here is the visual style used throughout this guide:

ParkingLot

- floors : Floor[\*]
- feeStrategy : FeeStrategy

+ park(v) : Ticket
+ unpark(t) : Money

FeeStrategy«interface»

+ fee(type, mins) : Money

SpotType «enum»

Motorcycle
Compact
Large

#### The arrow notation — this is what to read in every diagram below

Throughout this guide, relationships are **drawn** as arrows (rendered so they're always crisp). Here is the full key — memorise the four shapes:

The five UML arrows. Every diagram below uses exactly these shapes.

**Composition vs Aggregation, the memorable version:** a `Car` **composes** an `Engine` (scrap the car, the engine is gone). A `Playlist` **aggregates** `Song`s (delete the playlist, the songs still exist). Composition = filled diamond = owns. Aggregation = hollow diamond = borrows.

#### The four UML diagram types (know when each helps)

- **Class diagram** — boxes + relationship lines. The one you'll actually draw in ~90% of LLD rounds.
- **Sequence diagram** — objects across the top, messages flowing down time. Great to show a flow like "book a seat".
- **State machine diagram** — states + transitions. Essential for Vending Machine / ATM / order lifecycle.
- **Use-case diagram** — actors ↔ capabilities. Handy during the requirements step.

PHASE 3

## SOLID + principles (say these while designing)

Drop these terms as you design and you signal maturity. For each: the rule, and the "smell" it removes.

| Letter | Rule | Smell it fixes |
| --- | --- | --- |
| **S** — Single Responsibility | One class, one reason to change | "God class" doing 5 jobs |
| **O** — Open/Closed | Extend by adding classes, not editing old ones | Ever-growing `if/else` on type |
| **L** — Liskov Substitution | A subclass must work anywhere its base does | Subclass throws on an inherited method |
| **I** — Interface Segregation | Many small interfaces > one fat one | Empty / "not implemented" method bodies |
| **D** — Dependency Inversion | Depend on abstractions, inject them | `new Concrete()` buried in logic |

**DRY** (don't repeat yourself), **KISS** (keep it simple), **YAGNI** (don't build for imagined futures). As a fresher your risk is *over*-engineering — start with the simplest design, then say "if we needed X I'd add pattern Y here." That judgment scores higher than cramming in patterns.

#### The one to show in code — Open/Closed via a strategy

```
// Adding UPI later = a NEW class. We never touch checkout code again. That's OCP.
class PaymentMethod { public: virtual bool pay(double) = 0; virtual ~PaymentMethod()=default; };
class CardPayment : public PaymentMethod { public: bool pay(double a) override { /*...*/ return true; } };
class UpiPayment  : public PaymentMethod { public: bool pay(double a) override { /*...*/ return true; } };
```

PHASE 4

## Design patterns — learn the *problem*, not the diagram

A pattern is a named, reusable answer to a recurring design problem. You don't need all 23; these 8 cover almost every LLD interview. For each, remember the **one situation that triggers it**.

#### Strategy — "there are several interchangeable ways to do one thing"

Trigger words: pricing, selection, sorting, splitting, matching. Put each algorithm behind a tiny interface and let the owner hold a pointer to one.

```
class SpotStrategy {                       // the family of algorithms
public:
    virtual shared_ptr<Spot> find(vector<shared_ptr<Spot>>& spots) = 0;
    virtual ~SpotStrategy() = default;
};
class NearestFirst : public SpotStrategy { /* pick first free spot */ };
class RandomSpot   : public SpotStrategy { /* pick a random free spot */ };
// The owner just holds:  unique_ptr<SpotStrategy> strategy;  and calls strategy->find(...)
```

#### State — "the object behaves differently depending on what mode it's in"

Trigger: a lifecycle (Idle → HasMoney → Dispensing). Make each state a class; each handles the same events differently and returns the next state. Kills giant `if(state==...)` chains.

#### Factory — "create objects without hard-coding which class"

```
enum class VehicleType { Car, Bike, Truck };
class VehicleFactory {
public:
    static unique_ptr<Vehicle> create(VehicleType t, string plate) {
        switch (t) {
            case VehicleType::Car:   return make_unique<Car>(plate);
            case VehicleType::Bike:  return make_unique<Bike>(plate);
            case VehicleType::Truck: return make_unique<Truck>(plate);
        }
        throw invalid_argument("unknown vehicle type");
    }
};
```

#### Singleton — "exactly one shared instance" (logger, config, registry)

```
class Logger {
public:
    static Logger& instance() {   // thread-safe since C++11: the static is built once
        static Logger only;
        return only;
    }
    Logger(const Logger&) = delete;            // no copying a singleton
    Logger& operator=(const Logger&) = delete;
private:
    Logger() = default;
};
```

#### Observer — "when X changes, notify everyone interested"

```
class Observer { public: virtual void update(const string& msg) = 0; virtual ~Observer()=default; };
class Subject {
    vector<Observer*> subscribers;
public:
    void subscribe(Observer* o) { subscribers.push_back(o); }
    void notifyAll(const string& msg) { for (auto* o : subscribers) o->update(msg); }
};
```

#### Decorator — "add optional features by wrapping, not subclassing"

```
class Beverage { public: virtual double cost() = 0; virtual ~Beverage()=default; };
class Espresso : public Beverage { public: double cost() override { return 2.0; } };
class Milk : public Beverage {                 // wraps another beverage and adds to it
    unique_ptr<Beverage> inner;
public:
    Milk(unique_ptr<Beverage> b) : inner(move(b)) {}
    double cost() override { return inner->cost() + 0.5; }
};
// auto drink = make_unique<Milk>(make_unique<Espresso>());  // cost = 2.5
```

#### Command — "turn an action into an object" (undo, queue, schedule)

#### Chain of Responsibility — "pass a request down a line of handlers until one takes it"

Perfect for a logger (levels) or an ATM cash dispenser (denominations). Shown in Q8/Q11.

#### Quick picker

| The prompt has… | Reach for |
| --- | --- |
| interchangeable algorithms | Strategy |
| a lifecycle / modes | State |
| create objects by type | Factory |
| one shared instance | Singleton |
| notify subscribers | Observer |
| optional add-ons | Decorator |
| undo / queue actions | Command |
| request → chain of handlers | Chain of Responsibility |

PHASE 4½

## Eight more patterns worth knowing

The previous eight cover most interviews. These eight come up often enough that recognising the name — and knowing the one situation each solves — is worth an hour of your time. Each gets its trigger, a correct UML sketch, and the shortest honest code.

### 9 · Builder — construct a complicated object step by step

**Trigger:** an object has many optional fields, and you are staring down a constructor with eight parameters (or six overloads of it).

```
Pizza p = Pizza::Builder().size(12).cheese().olives().build();
// instead of: Pizza p(12, true, true, false, false, "thin", 0);   // what is false #3?
```

**Say this:** "A builder makes the call site self-documenting and lets me validate the whole object once in `build()`, rather than trusting a long positional argument list."

### 10 · Adapter — make an incompatible interface fit

**Trigger:** you have a class that does what you need but exposes the wrong method names or shapes — usually a third-party library or legacy code you cannot change.

```
class StripeAdapter : public PaymentMethod {   // our interface
    StripeSDK sdk;                              // their class, unchanged
public:
    bool pay(double amount) override {
        return sdk.chargeCard(amount * 100);    // translate: rupees -> paise, rename
    }
};
```

### 11 · Composite — treat one thing and a group of things the same way

**Trigger:** a tree-shaped structure where clients should not care whether they hold a leaf or a container. File systems, UI layouts, org charts, nested menus.

**The self-referential arrow is the whole pattern.** `Folder` holds a list of `FileNode`, and because `Folder` *is* a `FileNode`, folders nest arbitrarily. Calling `size()` on the root recurses through the entire tree, and the caller never writes a single type check.

### 12 · Template Method — fix the steps, vary the details

**Trigger:** several classes follow the *same sequence* of steps but differ in one or two of them.

```
class DataExporter {
public:
    void exportData() {          // the template: the ORDER is fixed here
        auto rows = fetch();      // shared
        auto body = format(rows); // varies  <- subclass decides
        write(body);              // shared
    }
protected:
    virtual string format(const Rows&) = 0;   // the hook subclasses must fill
private:
    Rows fetch();
    void write(const string&);
};
class CsvExporter  : public DataExporter { string format(const Rows&) override; };
class JsonExporter : public DataExporter { string format(const Rows&) override; };
```

**Template Method vs Strategy — a favourite follow-up.** Both let behaviour vary. Template Method varies it via **inheritance** and fixes the skeleton in the base class (compile-time, one hook). Strategy varies it via **composition** and can be swapped at runtime. Prefer Strategy when the behaviour is genuinely independent; Template Method when the steps form one algorithm that must stay in order.

### 13 · Facade — one simple door to a complicated house

**Trigger:** a client needs a common task done, but it currently requires orchestrating five subsystems in the right order.

```
class OrderFacade {                 // hides the choreography
    Inventory inv; Payment pay; Shipping ship; Notifier notify;
public:
    bool placeOrder(Cart& c, PaymentMethod& pm) {
        if (!inv.reserve(c))     return false;
        if (!pay.charge(pm, c.total())) { inv.release(c); return false; }
        ship.schedule(c);
        notify.confirm(c);
        return true;
    }
};
// the caller writes one line instead of knowing all four subsystems
```

Facade does not add behaviour — it adds a *convenient entry point*. The subsystems remain usable directly for callers who need finer control.

### 14 · Proxy — a stand-in that controls access

**Trigger:** you want to add lazy loading, caching, access control, or logging *around* an object without changing it or its callers.

**Proxy vs Decorator:** both wrap an object with the same interface. A **Decorator** adds behaviour you asked for (milk on coffee). A **Proxy** controls *access* to the thing itself (lazy load, permission check, remote call). Same shape, different intent.

### 15 · Iterator — walk a collection without exposing how it is stored

**Trigger:** you want callers to traverse your collection without learning whether it is a vector, a tree, or a linked list.

```
class Playlist {
    vector<Song> songs;
public:
    // expose iteration, not the container
    vector<Song>::iterator begin() { return songs.begin(); }
    vector<Song>::iterator end()   { return songs.end(); }
};
for (auto& s : playlist) play(s);   // caller never learns it is a vector
```

You use this constantly in C++ without naming it. Worth mentioning if asked "how would clients traverse this?" — swapping the internal container later then breaks nobody.

### 16 · Mediator — stop objects from all knowing each other

**Trigger:** many components each hold references to many others, and the wiring has become a web. Route their communication through one hub instead.

Air-traffic control is the standard example: planes talk to the tower, never to each other. In LLD interviews this appears in chat rooms, and in UI dialogs where many widgets must react to one another.

### The full picker, all sixteen

| The problem says… | Pattern | Category |
| --- | --- | --- |
| several interchangeable algorithms | Strategy | Behavioural |
| behaviour depends on a mode or lifecycle | State | Behavioural |
| create objects by type | Factory | Creational |
| exactly one shared instance | Singleton | Creational |
| notify many when one changes | Observer | Behavioural |
| optional add-ons, layered | Decorator | Structural |
| undo / queue / schedule actions | Command | Behavioural |
| request passes down handlers | Chain of Responsibility | Behavioural |
| many optional constructor fields | **Builder** | Creational |
| incompatible third-party interface | **Adapter** | Structural |
| tree where leaf and group behave alike | **Composite** | Structural |
| same steps, one varying step | **Template Method** | Behavioural |
| simplify a complicated subsystem | **Facade** | Structural |
| lazy load / access control / caching | **Proxy** | Structural |
| traverse without exposing storage | **Iterator** | Behavioural |
| too many objects wired together | **Mediator** | Behavioural |

**A word of restraint.** Knowing sixteen patterns is not permission to use sixteen patterns. In a 45-minute interview you will legitimately reach for one or two. The value of the rest is *recognition* — so that when the interviewer asks "how would you make this extensible?" you can name the right tool in one sentence and move on.

PHASE 5 ★ CORE

## How to think: from English → UML → code

This is the skill the whole guide is built around. Given any prompt, you run the same pipeline. Do it slowly here; by Q15 it's automatic.

### Part A — turn English into a design (the noun/verb trick)

**Underline the nouns.** Nouns are candidate **classes** or **attributes**. "A parking lot has floors; each floor has spots; a vehicle gets a ticket." → classes: ParkingLot, Floor, Spot, Vehicle, Ticket.

**Underline the verbs.** Verbs are candidate **methods**. "park a vehicle, pay on exit, find a spot." → methods: park(), pay(), findSpot().

**Decide: is-a or has-a?** "A Car **is a** Vehicle" → inheritance. "A Floor **has** Spots" → composition/aggregation. Ask "if I destroy the whole, should the part die too?" Yes → composition (◆, owns). No → aggregation (◇, borrows).

**Spot the fixed categories → enums.** Spot sizes, vehicle types, order status. Anything from a small closed set becomes an `enum class`, not a string.

**Find what varies → a Strategy or State.** "Pricing could be hourly or flat" (varies → Strategy). "Behaviour depends on whether money is inserted" (modes → State). This is where patterns enter — only where something actually changes.

**Assign responsibilities (SRP).** Each class should do one job. If ParkingLot is computing fees *and* printing tickets *and* choosing spots, split those out.

### Part B — the UML → Code translation table (memorise this)

Once you have a class diagram, code is a **mechanical translation**. Every UML element has a direct C++ form:

| UML element |  | C++ |
| --- | --- | --- |
| Class box | → | `class Foo { ... };` |
| Attribute `- x : int` | → | private data member `int x;` |
| Method `+ f() : R` | → | public member function `R f();` |
| «interface» (all methods abstract) | → | class with `virtual … = 0;` + virtual dtor |
| «enum» | → | `enum class T { ... };` |
| Inheritance ──▷ | → | `class D : public B { ... };` |
| Composition ◆── (owns) | → | value member, or `unique_ptr<Part>` |
| Aggregation ◇── (borrows) | → | `shared_ptr<Part>` member |
| Association (knows) | → | pointer / reference member |
| Multiplicity `1 → *` (one-to-many) | → | `vector<Part>` (or `vector<shared_ptr<Part>>`) |
| Dependency ⇢ (uses briefly) | → | method parameter |
| "holds a Strategy" | → | `unique_ptr<Strategy>` member, injected |

### Part C — a full worked micro-example (do this end-to-end once)

Prompt: *"Model a coffee shop: an order contains drinks; each drink has a size and a price; the shop can price orders using different rules."* Watch the pipeline run.

##### Step 1–2 · nouns & verbs

Nouns → `CoffeeShop`, `Order`, `Drink`, size. Verbs → `addDrink`, `total`, `price`. "Different pricing rules" = something varies → **Strategy**.

##### Step 3 · draw the UML

Read it: "an Order owns many Drinks; the CoffeeShop delegates pricing to a PricingStrategy; RegularPricing and HappyHour implement it."

##### Step 4 · translate box-by-box (this is the whole trick)

```
#include <bits/stdc++.h>
using namespace std;
using Money = int;

// «enum» Size  -->  enum class
enum class Size { Small, Medium, Large };

// Class box "Drink": attributes become private members, methods become public functions
class Drink {
    string name;
    Size   size;
    Money  basePrice;
public:
    Drink(string n, Size s, Money p) : name(move(n)), size(s), basePrice(p) {}
    Money getBasePrice() const { return basePrice; }   // "+ getBasePrice() : Money"
    Size  getSize()      const { return size; }
};

// Order ◆── Drink  with multiplicity 1..*  -->  a vector of Drinks (owned by value)
class Order {
    vector<Drink> drinks;
public:
    void addDrink(const Drink& d) { drinks.push_back(d); }
    const vector<Drink>& getDrinks() const { return drinks; }
};

// «interface» PricingStrategy  -->  pure virtual class + virtual destructor
class PricingStrategy {
public:
    virtual Money total(const Order& order) = 0;
    virtual ~PricingStrategy() = default;
};

// "──▷ PricingStrategy" (inheritance): each rule implements total()
class RegularPricing : public PricingStrategy {
public:
    Money total(const Order& order) override {
        Money sum = 0;
        for (const auto& d : order.getDrinks()) sum += d.getBasePrice();
        return sum;
    }
};
class HappyHour : public PricingStrategy {          // 50% off — a NEW class, no edits elsewhere (OCP)
public:
    Money total(const Order& order) override {
        Money sum = 0;
        for (const auto& d : order.getDrinks()) sum += d.getBasePrice();
        return sum / 2;
    }
};

// CoffeeShop ◇── PricingStrategy  -->  holds an injected strategy pointer
class CoffeeShop {
    unique_ptr<PricingStrategy> pricing;
public:
    CoffeeShop(unique_ptr<PricingStrategy> p) : pricing(move(p)) {}
    void setPricing(unique_ptr<PricingStrategy> p) { pricing = move(p); }
    Money checkout(const Order& order) { return pricing->total(order); }
};
```

##### Step 5 · run the happy path

```
int main() {
    Order order;
    order.addDrink(Drink("Latte",     Size::Large,  300));
    order.addDrink(Drink("Espresso",  Size::Small,  150));

    CoffeeShop shop(make_unique<RegularPricing>());
    cout << shop.checkout(order) << "\n";     // 450

    shop.setPricing(make_unique<HappyHour>()); // swap the algorithm at runtime
    cout << shop.checkout(order) << "\n";     // 225
}
```

**That's the entire method.** Notice you never "invented" code — each line came from a box, an arrow, or a multiplicity. Every one of the 15 deep-dives below repeats exactly these five steps. When you get stuck in an interview, go back to nouns and verbs.

PHASE 5½

## From a blank file to working code

This is the phase that turns a design into something you can actually type. You have done 600+ DSA problems, so writing C++ is not your problem — but LLD code fails for a different reason than DSA code does, and it is worth naming that reason before anything else.

**Why LLD coding feels harder than DSA even when it is easier.** In a DSA problem the difficulty is the *idea*. Once you see the two-pointer trick, the code is twenty lines and there is exactly one place to put them. In LLD the idea is usually the easy part — you already know a Parking Lot has spots and vehicles. The difficulty is that a blank file can be filled in a hundred different orders, and most of those orders force you to stop and rewrite something you already typed. So the skill you are missing is not C++. It is **having one fixed order that you always type in**, so your hands know what comes next while your mouth keeps talking to the interviewer. That order is this whole phase.

### The one rule everything else follows

**Rule:** write a class only after every type it mentions already exists above it in the file.

That is it. Obey that one rule and you never write a forward declaration, never split into headers, never scroll back up to patch something, and the file compiles top-to-bottom in a single pass. Break it — by starting with the exciting class, the `ParkingLot` itself — and you immediately need three types that do not exist yet, so you either stub them badly or you jump around the file, and jumping around the file in front of an interviewer is what looks like not knowing how to code.

**Say this once at the start and never think about it again:** *"I'll write this as a single file for the interview — in real code these would be separate headers, but let's keep it readable here."* That sentence buys you permission to skip all header ceremony, and interviewers universally accept it.

### The eight-step build order

Every LLD problem in existence decomposes into these eight buckets, in this order. The **Where it comes from** column tells you how to find each bucket in the notes you already made during the "how to think" step — you are not inventing anything here, just sorting.

| # | Bucket | Where it comes from | Time |
| --- | --- | --- | --- |
| 1 | **Enums** — closed sets of values | Any noun in your notes with a fixed, finite, never-growing list: suits, sizes, statuses, log levels, directions. | ~2 min |
| 2 | **Value objects** — data, no identity | Small nouns where two instances with the same fields are interchangeable: a Card, a Money, a Position, a TimeSlot. | ~3 min |
| 3 | **Entities** — data with identity | Nouns you would put an `id` on because you need to tell two of them apart even when the fields match: Vehicle, Book, User, Ticket, Spot. | ~5 min |
| 4 | **Interfaces** — the things that vary | Exactly your answer to "what varies?". Each bullet becomes one pure-virtual class. **Write the interface before any implementation of it.** | ~3 min |
| 5 | **Concrete strategies** | One class per option you listed under each varying thing. Usually five to ten lines each. | ~5 min |
| 6 | **Containers / repositories** | Whoever owns the collections. The class that holds `vector<...>` of the entities and can look them up. | ~5 min |
| 7 | **Service / manager** — the public API | The verbs from your notes, as methods: `park()`, `borrow()`, `book()`. This is where the patterns get wired together. | ~8 min |
| 8 | **`main()`** — one happy path | Eight to twelve lines proving a single scenario end to end. Never skip this. | ~3 min |

**How to read the order off your own UML.** Draw the arrows, then look for the boxes with *no outgoing arrows* — boxes that point at nobody and depend on nothing. Those are your enums and value objects, and they get typed first. Then repeatedly take whichever box has all of its targets already written. You are running a topological sort on your class diagram, which is a thing you have done a hundred times in graph problems; it is just Kahn's algorithm on boxes instead of nodes.

### The five mechanical moves

Almost all LLD C++ is these five snippets rearranged. Learn them as muscle memory — typed without thinking — so that all your attention is free for the design conversation.

##### Move 1 — declare an interface

```
class PricingStrategy {                        // an interface: no data, all pure virtual
public:
    virtual ~PricingStrategy() = default;      // ALWAYS. deleting through a base pointer
                                               // without this is undefined behaviour.
    virtual double price(int minutes) const = 0;   // "= 0" makes it pure virtual
};
```

**The virtual destructor is not optional politeness.** If you own children through a base pointer and the base destructor is not virtual, `delete` destroys only the base part and silently leaks the derived part. Interviewers do look for this line. Type it automatically, every time, immediately after the opening `public:`.

##### Move 2 — own a polymorphic collection

```
vector<unique_ptr<ParkingSpot>> spots;     // OWNS them. Destroying the lot destroys the spots.
                                           // unique_ptr because polymorphic + sole owner.

vector<Card> cards;                        // value type, no polymorphism -> store by value.
                                           // Simpler and faster. Do NOT reach for pointers here.

vector<Observer*> observers;               // does NOT own. The observers outlive this object.
                                           // Raw pointer = "I know about you, I don't manage you."
```

**The decision is one question:** *if this object is destroyed, should the thing it points to die with it?* Yes → `unique_ptr` (composition, the filled diamond). No → raw pointer or reference (aggregation, the hollow diamond). Shared ownership is rare in interview LLD; if you find yourself reaching for `shared_ptr` everywhere, you have probably not decided who owns what.

##### Move 3 — inject a dependency through the constructor

```
class ParkingLot {
    unique_ptr<PricingStrategy> pricing;               // held as the INTERFACE type
public:
    explicit ParkingLot(unique_ptr<PricingStrategy> p)
        : pricing(move(p)) {}                          // move: unique_ptr cannot be copied

    void setPricing(unique_ptr<PricingStrategy> p) { pricing = move(p); }   // swap at runtime
    double bill(int mins) const { return pricing->price(mins); }
};

// at the call site:
ParkingLot lot(make_unique<HourlyPricing>());
```

**This single snippet is the Strategy pattern.** Interviewers ask "what if pricing changes?" in almost every design; the answer is always this shape. Note `make_unique` rather than raw `new`, and `move()` rather than a copy — forgetting `move` gives you the "use of deleted function" error, which is the single most common compile failure in LLD code.

##### Move 4 — look something up in O(1)

```
unordered_map<string, Ticket> activeTickets;        // id -> object
unordered_map<VehicleSize, vector<ParkingSpot*>> freeBySize;   // bucketed index

Ticket* find(const string& id) {
    auto it = activeTickets.find(id);
    return it == activeTickets.end() ? nullptr : &it->second;
}
```

**Say the complexity out loud when you type it.** "I'll index the free spots by size in a hash map so finding a spot is O(1) rather than scanning the floor." That one sentence is worth more than the code — it shows you chose the container rather than defaulted to it. Choosing containers deliberately is exactly the DSA muscle you already have; LLD rounds reward it just as much.

##### Move 5 — the singleton (and when not to)

```
class Logger {
    Logger() = default;
public:
    Logger(const Logger&) = delete;             // no copying
    Logger& operator=(const Logger&) = delete;
    static Logger& getInstance() {              // Meyers singleton:
        static Logger instance;                 // thread-safe since C++11, lazy, no leak
        return instance;
    }
};
```

**Use it for exactly one thing per design, or not at all.** Loggers and config are fair game. A singleton `ParkingLot` is a trap — the follow-up "now support multiple lots" then requires you to tear up your design in front of the interviewer, and they ask that follow-up precisely because they saw the singleton. If you do use one, volunteer the trade-off before they raise it: "singleton here makes it hard to test and hard to have two of them — I'm accepting that for the logger only."

### Compile checkpoints

You will not have a compiler in the interview, so you run the compiler in your head — but only at two fixed moments, not continuously. Pausing to check at these two points catches nearly every error that would otherwise embarrass you later.

| After step | What you check, out loud, in about ten seconds |
| --- | --- |
| **3** (entities done) | Every type named in a field is defined above it. Every class with children has a virtual destructor. Every constructor initialises every field. |
| **5** (strategies done) | Every concrete class implements *all* the pure virtuals of its base — matching names, matching parameter types, matching `const`. A signature that differs by a stray `const` silently leaves the class abstract. |

**Put `override` on every overriding method.** It costs one word and turns "my class is mysteriously still abstract" — a bug that is genuinely hard to spot on a whiteboard — into an error the compiler points straight at. It also signals to the interviewer that you write modern C++.

### The 45-minute budget

A new-grad LLD round is roughly 45 minutes and you are not expected to produce a complete program. You are expected to produce a *convincing* one. Here is where the time actually goes.

| Minutes | What you are doing | Written down? |
| --- | --- | --- |
| 0–5 | Clarifying questions, scope agreement | A short bullet list of what is in and out |
| 5–12 | Nouns, verbs, what varies → the class list | Boxes with names, no methods yet |
| 12–20 | UML: relationships, multiplicity, patterns | The diagram |
| 20–38 | **Code**, in the eight-step order | Steps 1–7, narrating as you go |
| 38–42 | `main()` happy path + walk through it | Step 8 |
| 42–45 | Follow-ups: concurrency, scale, extension | Talk only |

Eighteen minutes of typing is not much. So decide in advance what gets written in full and what gets a one-line body.

##### Write in full

- All enums — they are three seconds each
- Every class's fields and its constructor
- Every interface, complete
- The two or three methods carrying the actual logic
- `main()`

##### Signature + one-line body, and say "trivial"

- Getters and setters — write two, then say "the rest are the same"
- Input validation and error paths
- `toString` / printing helpers
- Persistence, database, network — stub behind an interface
- Any method the interviewer has not asked about

**The sentence that buys you time:** "I'll leave the getters implied and focus on `assignSpot`, since that's where the interesting decision is — shout if you want me to fill in the rest." Interviewers almost always say yes. You have just converted ten minutes of typing into ten minutes of design conversation, which is what they are actually scoring.

### Worked demo — a whole design, typed in order

Watch the eight steps run on a problem small enough to see all at once. **Design a ride-fare calculator:** three ride types, fares computed differently for normal and surge conditions, and a trip record you can print. This is not one of the fifteen — it is deliberately small so the *order* is the only thing to notice.

**Enums first — the closed sets.** "Ride type" and "surge or not" are fixed lists. Nothing depends on them being written later, and everything below references them, so they go at the very top.

```
#include <bits/stdc++.h>
using namespace std;

enum class RideType { Mini, Sedan, SUV };
```

**Value objects — data with no identity.** A `Location` is just two doubles; two locations with the same coordinates *are* the same location. No id, no pointers, passed around by value or const-reference. It only mentions `double`, so it is safe to write now.

```
class Location {
    double lat, lon;
public:
    Location(double la, double lo) : lat(la), lon(lo) {}
    double distanceTo(const Location& o) const {          // straight-line, good enough
        double dx = lat - o.lat, dy = lon - o.lon;
        return sqrt(dx * dx + dy * dy) * 111.0;           // degrees -> km, roughly
    }
};
```

**Entities — data with identity.** A `Trip` has an id: two trips with identical pickup and drop are still different trips. Notice it mentions `Location` and `RideType`, both of which now exist above it. The rule is holding.

```
class Trip {
    string id;
    Location pickup, drop;
    RideType type;
    double fare = 0;
public:
    Trip(string i, Location p, Location d, RideType t)
        : id(move(i)), pickup(p), drop(d), type(t) {}

    double distanceKm() const { return pickup.distanceTo(drop); }
    RideType getType()  const { return type; }
    void   setFare(double f)  { fare = f; }

    void print() const {
        cout << fixed << setprecision(2)          // set it once, before anything numeric
             << "Trip " << id << " | " << distanceKm()
             << " km | fare = " << fare << "\n";
    }
};
```

**Checkpoint 1.** Every type used is defined above. No inheritance yet, so no virtual destructors needed yet. Every constructor sets every field. Good — keep going.

**The interface — what varies.** Ask the question: *what could the interviewer change their mind about?* Pricing. Always pricing. So pricing becomes an interface, written **before** any of its implementations — because the implementations mention it, not the other way round.

```
class FareStrategy {
public:
    virtual ~FareStrategy() = default;
    virtual double compute(const Trip& t) const = 0;
    virtual string name() const = 0;
};
```

**The concrete strategies.** One class per option. Each is tiny, and adding a fourth later touches nothing that already exists — that is the open/closed principle you will name out loud when the interviewer asks for a new fare rule.

```
class NormalFare : public FareStrategy {
    static double rateFor(RideType t) {
        switch (t) {
            case RideType::Mini:  return 8.0;
            case RideType::Sedan: return 12.0;
            case RideType::SUV:   return 18.0;
        }
        return 8.0;
    }
public:
    double compute(const Trip& t) const override {
        return 25.0 + rateFor(t.getType()) * t.distanceKm();   // base + per-km
    }
    string name() const override { return "normal"; }
};

class SurgeFare : public FareStrategy {
    double multiplier;
    NormalFare base;                       // reuse rather than duplicate the table
public:
    explicit SurgeFare(double m) : multiplier(m) {}
    double compute(const Trip& t) const override {
        return base.compute(t) * multiplier;
    }
    string name() const override {
        ostringstream os;                                  // to_string(double) gives "1.800000"
        os << "surge x" << setprecision(2) << multiplier;
        return os.str();
    }
};
```

**Checkpoint 2.** Both subclasses implement *both* pure virtuals, with identical signatures including the trailing `const`. Both carry `override`. Neither is still abstract. This is the checkpoint that catches the most bugs.

**The container.** Somebody has to own the trips. Here it is trivial — one vector — but in a real design this is where the hash-map indexes live, and it is worth keeping it as its own class so lookups do not clutter the service.

```
class TripRepository {
    vector<Trip> trips;
public:
    void add(const Trip& t) { trips.push_back(t); }
    const vector<Trip>& all() const { return trips; }
};
```

**The service — the public API.** This is the class the interviewer will call methods on, and the only one that knows the pieces fit together. Note it holds the *interface* type, takes it through the constructor, and exposes a setter so the strategy can be swapped at runtime.

```
class RideService {
    TripRepository repo;
    unique_ptr<FareStrategy> fareStrategy;
    int counter = 0;
public:
    explicit RideService(unique_ptr<FareStrategy> f) : fareStrategy(move(f)) {}

    void setFareStrategy(unique_ptr<FareStrategy> f) { fareStrategy = move(f); }

    Trip bookTrip(Location from, Location to, RideType type) {
        Trip t("T" + to_string(++counter), from, to, type);
        t.setFare(fareStrategy->compute(t));        // the one line the whole design exists for
        repo.add(t);
        return t;
    }
    string currentPricing() const { return fareStrategy->name(); }
};
```

**`main()` — prove one happy path.** Book a trip, switch the strategy, book the same trip again, show the fare changed. Twelve lines that demonstrate the entire point of the design. Never skip this step: it is what converts "here are some classes" into "here is a working system".

```
int main() {
    Location home(12.9716, 77.5946), office(12.9352, 77.6245);

    RideService svc(make_unique<NormalFare>());
    cout << "pricing: " << svc.currentPricing() << "\n";
    svc.bookTrip(home, office, RideType::Sedan).print();

    svc.setFareStrategy(make_unique<SurgeFare>(1.8));     // swapped at runtime
    cout << "pricing: " << svc.currentPricing() << "\n";
    svc.bookTrip(home, office, RideType::Sedan).print();
    return 0;
}
```

**Real output** (this was compiled with `g++ -std=c++17`, not guessed):
`pricing: normal`
`Trip T1 | 5.23 km | fare = 87.75`
`pricing: surge x1.8`
`Trip T2 | 5.23 km | fare = 157.94`
Same trip, same distance, fare up by exactly 1.8× — and not one line of `Trip`, `Location` or `RideService` changed to make that happen. That is the payoff of putting the interface at step 4.

**Notice what never happened.** You never scrolled up. You never wrote a forward declaration. You never had to change a class you had already finished. Every single line compiled the moment it was typed, because every type it mentioned was already above it. That is the entire method — and it works identically on Splitwise, which is thirty times bigger.

### The six compile errors you will actually hit

When you practise these on a real compiler, these are the errors that show up. Recognising them by shape saves minutes.

| Error message | What it really means | Fix |
| --- | --- | --- |
| `cannot declare field to be of abstract type` | You stored an abstract base *by value* — `vector<Vehicle>` instead of pointers. | `vector<unique_ptr<Vehicle>>` |
| `use of deleted function 'unique_ptr(const unique_ptr&)'` | You tried to copy a `unique_ptr` — usually passing one into a constructor. | Wrap it in `move(...)` |
| `is abstract because the following virtual functions are pure` | Your override does not match the base signature — nine times out of ten a missing trailing `const`. | Add `override` so the compiler names the real culprit |
| `no matching function for call to 'Base::Base()'` | The base has no default constructor and the derived one never calls the real base constructor. | Call it in the init list: `Derived(...) : Base(...)` |
| `undefined reference to vtable for X` | You declared a virtual method and never gave it a body, but also never marked it `= 0`. | Either add `= 0` or write a body |
| `passing 'const X' as 'this' discards qualifiers` | A `const` method is calling a non-`const` one. | Mark the callee `const` too |

### How to practise this in a week

Reading this phase teaches you nothing on its own — the whole point is hand memory. Here is the progression that actually builds it, and it is far shorter than it looks because the later passes are fast.

**Pass 1 — copy with understanding.** Take Q1, Q2 and Q3. Type the code out yourself into a real file and compile it. Not copy-paste — type it, so your hands learn the shapes. Fix every error yourself. Roughly 25 minutes each.

**Pass 2 — from the diagram only.** Same three problems, next day, but this time look only at the UML diagram and write the code without reading the solution. Compare afterwards. You will get maybe 80% of it, and the 20% you miss is exactly your weak spot.

**Pass 3 — from the problem statement only.** Q4 through Q8. Read only the one-line problem, do nouns/verbs/what-varies yourself, draw the UML, then code it. Check against the guide at the end, not during.

**Pass 4 — on a timer, out loud.** Q9 onwards, 40 minutes on a clock, narrating every decision as if someone were listening. Talking and typing at the same time is a genuinely separate skill and it is the one that breaks in real interviews. Record yourself once; it is uncomfortable and extremely useful.

**Pass 5 — the cold start.** Pick any problem from the practice bank in Phase 7 that has no solution written here, and do the whole thing on a timer. If you can do that, you are ready.

**If you only do one thing:** do Pass 1 on the three easy problems tonight, on a real compiler. The gap between "I understand this design" and "I can type this design" closes almost entirely on the first pass — and it is the only gap you actually have, since you already know C++ and you already know the patterns.

PHASE 6

## The answering framework (what to say, minute by minute)

Content is Phase 5; this is the **choreography** for a ~45-minute round. Say the step names out loud.

| Step | Time | Do | Say |
| --- | --- | --- | --- |
| 1 · Clarify | 5 min | Ask functional + non-functional Qs; state scope & assumptions | "Before designing — are we handling payments? multiple floors? concurrency? I'll assume X and treat Y as out of scope." |
| 2 · Nouns → entities | 5 min | List candidate classes + enums (Phase 5A) | "Key entities: ParkingLot, Floor, Spot, Vehicle, Ticket; SpotType is an enum." |
| 3 · Relationships / UML | 5 min | Draw boxes, mark ◆ ◇ ──▷, multiplicities | "Lot composes floors; floor aggregates spots; ticket associates a vehicle with a spot." |
| 4 · Skeletons + APIs | 10 min | Class declarations + method signatures; decide ownership | "Here's the public API: park(v)→Ticket, unpark(t)→fee." |
| 5 · Main flow | 12 min | Code the happy path end-to-end | "Let me implement park → ticket → exit → pay." |
| 6 · Refine & extend | 8 min | Add a pattern where it earns its place; edge cases; tests; concurrency | "Spot selection varies, so I'll extract a Strategy. Edge cases: full lot, invalid ticket, concurrent entries." |

**Behavioural signals you are also being scored on:** clarifying = *Customer Obsession / Dive Deep*; simple-first-then-extend = *Bias for Action / Invent & Simplify*; edge cases + tests + thread-safety = *Insist on the Highest Standards*; naming a tradeoff = *Earn Trust*.

#### Traps that sink freshers

Coding before clarifying · over-engineering (KISS/YAGNI) · god classes (SRP) · giant `if/else` on type or state (use Strategy/State) · forgetting extensibility (they *will* ask "now add type Z") · no edge cases/tests · going silent. Talk the whole time — they grade your reasoning, not just the final code.

WORKED DEEP-DIVES

## Design a Deck of Cards

Commonly asked with the classic "array vs linked list?" follow-up.

##### Clarify

Standard 52 cards, 4 suits × 13 ranks. Jokers? **No by default.** Need `shuffle()` + `deal()`; support a game (Blackjack) with multiple hands.

##### How to think

**Nouns:** card, deck, hand, player, game. Suit and rank are fixed sets → enums.

**Verbs:** shuffle, deal, add-to-hand, score.

**has-a:** a Deck **owns** Cards (◆, 1→52); a Hand **owns** Cards. A Card is a tiny value type — no pointers needed, store by value.

**What varies?** the game rules → make `Game` abstract (Strategy/Template Method) so Blackjack/Poker reuse Deck & Card.

##### UML

Deck owns its 52 Cards (by value); a Hand holds cards; the Game just uses a Deck and Hands.

##### UML → code

|  |  |  |
| --- | --- | --- |
| Suit/Rank «enum» | → | `enum class Suit{...}; enum class Rank{...};` |
| Deck ◆── Card (owns by value) | → | `vector<Card> cards;` (not pointers — cards are cheap values) |
| deal() from one end | → | an index `dealt` + `vector` = O(1) |

##### Build order — what to type, and in what order

This is the gentlest problem in the set, so we will go slowly and justify every line. Four classes, no patterns, no pointers. If you can type this one from memory you have the whole method.

**Enums — the closed sets.** Scan your noun list for anything with a fixed, finite membership. Suits: four, forever. Ranks: thirteen, forever. Both are enums, and they go at the very top because literally everything else mentions them.

```
enum class Suit { Hearts, Diamonds, Clubs, Spades };
enum class Rank { Ace = 1, Two, Three, Four, Five, Six, Seven,
                  Eight, Nine, Ten, Jack, Queen, King };
```

**Two deliberate choices here, and interviewers notice both.** `enum class` rather than plain `enum`, because a plain enum dumps `Ace`, `King` and friends into the surrounding namespace where they collide with everything. And `Ace = 1`, which makes the rest auto-number 2, 3, 4 … 13 — so `(int)rank` *is* the card's numeric value and you never write a lookup table. One character of foresight deletes fifteen lines later on.

**`Card` — the value object.** Ask the identity question: is the ace of spades in my hand a *different thing* from the ace of spades in yours? No — same suit, same rank, same card. No identity means no id field, and it means you store `Card` **by value** everywhere. No `new`, no `unique_ptr`, nothing to delete.

```
class Card {
    Suit suit; Rank rank;                      // private by default in a class
public:
    Card(Suit s, Rank r) : suit(s), rank(r) {} // initialiser list, not assignment in the body
    Rank getRank() const { return rank; }
    int  value()   const {                     // face cards = 10; the Ace is Hand's problem
        int r = (int)rank;
        return r >= 10 ? 10 : r;
    }
};
```

Both methods are `const` because neither changes the card. Marking them `const` is not decoration — without it you cannot call them on a `const Card&`, which is exactly how `Hand` will iterate them, and you would get the "discards qualifiers" error from the Phase 5½ table.

**`Deck` — where the one real decision lives.** A deck owns 52 cards. It only mentions `Card`, which now exists above it, so it is safe to write. The decision the interviewer is fishing for: *what container?* Dealing takes from one end and shuffling needs random access, so a `vector` with a moving index beats a linked list on both counts — O(1) deal, contiguous memory, and `std::shuffle` works directly on it.

Type the three methods in this order, because each is harder than the last: `reset()` (a nested loop), `shuffle()` (one library call), `deal()` (one bounds check plus an index bump).

```
class Deck {
    vector<Card> cards;          // vector, NOT list — see the follow-up
    int dealt = 0;               // everything before this index is already gone
public:
    Deck() { reset(); }
    void reset() {
        cards.clear(); dealt = 0;
        for (int s = 0; s < 4; ++s)
            for (int r = 1; r <= 13; ++r)
                cards.push_back(Card((Suit)s, (Rank)r));
    }
    ...
};
```

**The `dealt` index is the whole trick.** The obvious implementation is `cards.erase(cards.begin())`, which is O(n) because every remaining card shifts down — 52 cards makes that invisible, but it is the wrong instinct and an interviewer will poke at it. Never removing anything and just advancing a marker is O(1), and it makes `reset()` free. Say that out loud when you type the field.

**`Hand` — the only genuinely tricky logic.** Scoring is where the Ace bites: it is worth 1 or 11, whichever helps. The clean formulation is to count every ace as 1 first, then upgrade as many as still fit under 21.

```
int blackjackScore() const {
    int score = 0, aces = 0;
    for (const auto& c : cards) {              // const auto& — no copies
        score += c.value();                    // every ace counts as 1 here
        if (c.getRank() == Rank::Ace) ++aces;
    }
    while (aces-- > 0 && score + 10 <= 21)     // upgrade 1 -> 11 while it still fits
        score += 10;
    return score;
}
```

Why "+10" rather than recomputing? Because an ace already contributed 1, and 11 − 1 = 10. Two aces can never both be 11 (that is 22), and the loop handles that for free by checking the bound each time. Reach for this shape whenever a value has a better-if-it-fits alternative — it beats the branching version every time.

**Checkpoint.** Four types, each defined before it is used. No inheritance, so no virtual destructors needed. Every constructor sets every field. It compiles.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

enum class Suit { Hearts, Diamonds, Clubs, Spades };
enum class Rank { Ace = 1, Two, Three, Four, Five, Six, Seven,
                  Eight, Nine, Ten, Jack, Queen, King };

class Card {
    Suit suit; Rank rank;
public:
    Card(Suit s, Rank r) : suit(s), rank(r) {}
    Rank getRank() const { return rank; }
    int  value()   const {                     // face cards = 10, Ace handled by Hand
        int r = (int)rank;
        return r >= 10 ? 10 : r;
    }
};

class Deck {
    vector<Card> cards;      // a vector (array), NOT a linked list — see follow-up
    int dealt = 0;
public:
    Deck() { reset(); }
    void reset() {
        cards.clear(); dealt = 0;
        for (int s = 0; s < 4; ++s)
            for (int r = 1; r <= 13; ++r)
                cards.push_back(Card((Suit)s, (Rank)r));
    }
    void shuffle() {
        static mt19937 rng(random_device{}());
        std::shuffle(cards.begin(), cards.end(), rng);   // Fisher–Yates, uniform
        dealt = 0;
    }
    Card deal() {
        if (dealt >= (int)cards.size()) throw out_of_range("deck empty");
        return cards[dealt++];               // O(1): just advance the pointer
    }
    int remaining() const { return (int)cards.size() - dealt; }
};

class Hand {
    vector<Card> cards;
public:
    void add(const Card& c) { cards.push_back(c); }
    int blackjackScore() const {
        int score = 0, aces = 0;
        for (const auto& c : cards) {
            score += c.value();
            if (c.getRank() == Rank::Ace) ++aces;
        }
        while (aces-- > 0 && score + 10 <= 21) score += 10;   // Ace = 11 when it fits
        return score;
    }
};
```

##### Run it yourself

Paste the class code above plus this `main()` into one file and compile it. Note that the driver deliberately does **not** shuffle before checking scores — you want a deterministic run you can verify by hand, and "I made the test deterministic" is a good thing to say aloud.

```
int main() {
    Deck deck;
    cout << "fresh deck      : " << deck.remaining() << " cards\n";
    deck.deal(); deck.deal();
    cout << "after 2 deals   : " << deck.remaining() << " cards\n";
    deck.shuffle();                                   // shuffle also resets the index
    cout << "after shuffle   : " << deck.remaining() << " cards\n";

    Hand soft;                                        // Ace + King -> ace is worth 11
    soft.add(Card(Suit::Spades, Rank::Ace));
    soft.add(Card(Suit::Hearts, Rank::King));
    cout << "A + K           = " << soft.blackjackScore() << "\n";

    Hand hard;                                        // Ace + 9 + 5 -> ace must drop to 1
    hard.add(Card(Suit::Spades, Rank::Ace));
    hard.add(Card(Suit::Hearts, Rank::Nine));
    hard.add(Card(Suit::Clubs,  Rank::Five));
    cout << "A + 9 + 5       = " << hard.blackjackScore() << "\n";
    return 0;
}
```

**Output**
`fresh deck : 52 cards`
`after 2 deals : 50 cards`
`after shuffle : 52 cards`
`A + K = 21`
`A + 9 + 5 = 15`
The last two lines are the ones worth pointing at: the same ace scored 11 in one hand and 1 in the other, with no branching in `Hand` beyond that single `while`.

**The famous follow-up — array or linked list?** Use a **vector (array)**. Dealing is from one end (O(1) with an index) and `shuffle` needs random access, which a linked list can't do in O(1). Vectors are also cache-friendly. A linked list only wins for frequent middle inserts/deletes — a deck never does that.

**Follow-up 1 — "Support multiple games."** `class Game { virtual void play() = 0; };` with `BlackjackGame`, `PokerGame`. Deck/Card stay untouched (SRP + OCP).

**Follow-up 2 — "Add jokers / a multi-deck shoe."** Parameterise `reset(numDecks, withJokers)`. Card stays a plain value type.

**Follow-up 3 — "Is the shuffle fair?"** Yes — `std::shuffle` is Fisher–Yates, uniform given a good PRNG (`mt19937`).

Easy

## Design Tic-Tac-Toe

Clean modeling + easy extensibility to N×N / other board games.

##### Clarify

Generalise to an N×N board. Two players alternate. Win = a full row/col/diagonal; detect draw. Human players unless asked for AI.

##### How to think

**Nouns:** board, player, symbol (X/O), game. Symbol is a fixed set → enum.

**Verbs:** place a mark, check win, next turn.

**What varies?** the win rule (3-in-a-row vs Connect-4) → could be a Strategy; keep it simple first and mention it. Player could later be Human/AI → make `Player` extensible.

**Perf note:** after a move, only check lines through that cell → O(n), not the whole board O(n²).

##### UML

The Game owns the Board and has 2 Players; each grid cell holds a Symbol.

##### Build order — what to type, and in what order

One new idea over Q1: a class that **owns another class** (`Game` owns a `Board`) and holds turn state. Still no patterns, still no pointers.

**Enum, then the tiny struct.** A cell is empty, X, or O — three values, closed set, enum. And `Player` is a name plus a symbol with no behaviour at all, so make it a `struct` and move on; writing a full class with getters for two fields wastes a minute you will want later.

```
enum class Symbol { Empty, X, O };
struct Player { string name; Symbol sym; };     // struct = public by default. Fine for pure data.
```

**`Empty` as an enum value rather than a separate "is this cell occupied" flag** is a small thing that keeps `Board` honest — one array, one source of truth, no way for the two to disagree. Any time you catch yourself adding a boolean beside an enum, check whether it should just be another enum value.

**`Board` — the grid and the win check.** It mentions only `Symbol`, so it is next. Two things to get right. First, the constructor sizes the grid: `grid(n, vector<Symbol>(n, Symbol::Empty))` builds n rows of n empties in one expression. Second, `place()` validates and returns a bool rather than throwing — an invalid move is an ordinary outcome in a game, not an exceptional one.

```
bool place(int r, int c, Symbol s) {
    if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != Symbol::Empty) return false;
    grid[r][c] = s; ++filled; return true;      // one counter avoids rescanning for "full"
}
```

**The win check — this is the whole interview.** The naive version scans all rows, all columns and both diagonals after every move: O(n²). The insight is that **only the four lines through the square just played can possibly have changed**, so check exactly those: O(n).

```
bool wins(int r, int c, Symbol s) {
    bool row = true, col = true, diag = true, anti = true;
    for (int i = 0; i < n; ++i) {               // one pass, four accumulators
        if (grid[r][i]     != s) row  = false;
        if (grid[i][c]     != s) col  = false;
        if (grid[i][i]     != s) diag = false;
        if (grid[i][n-1-i] != s) anti = false;
    }
    return row || col || (r == c && diag) || (r + c == n - 1 && anti);
}
```

Read the return line carefully, because it is where people slip. The diagonal only counts *if the move was actually on it* — hence the `r == c` guard, and `r + c == n - 1` for the anti-diagonal. Without those guards a move at (0,1) could be declared a diagonal win because the diagonal happened to be full from earlier moves.

**The follow-up is guaranteed:** "how would you do this for an n×n board with a million cells?" The answer is counters — keep `rowCount[r]`, `colCount[c]`, `diagCount`, `antiCount`, increment the four that apply, and a win is any counter hitting n. That is O(1) per move. Mention it even if you do not write it; recognising that a scan can become a counter is exactly the DSA reflex they are testing.

**Checkpoint.** `Board` uses only `Symbol`. Constructor initialises `n`, `filled` and `grid`. Compiles.

**`Game` — composition and turn state.** `Game` holds a `Board` *by value*, which is composition in its purest form: destroy the game and the board goes with it, exactly the filled diamond in the diagram. The turn is an index that flips with `turn = 1 - turn` — a two-element toggle without a branch.

Order matters inside `move()`: place, then check win, then check draw, then flip the turn. Check the win *before* the draw or a winning final move gets reported as a draw — a genuinely common bug and a satisfying one to avoid out loud.

```
string move(int r, int c) {                // "" = continue | "invalid" | "draw" | winner name
    Player& p = players[turn];
    if (!board.place(r, c, p.sym)) return "invalid";
    if (board.wins(r, c, p.sym))  return p.name;   // win check BEFORE the draw check
    if (board.isFull())           return "draw";
    turn = 1 - turn;                               // only flip on a legal, non-final move
    return "";
}
```

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

enum class Symbol { Empty, X, O };
struct Player { string name; Symbol sym; };

class Board {
    int n, filled = 0;
    vector<vector<Symbol>> grid;
public:
    Board(int n) : n(n), grid(n, vector<Symbol>(n, Symbol::Empty)) {}
    bool place(int r, int c, Symbol s) {
        if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != Symbol::Empty) return false;
        grid[r][c] = s; ++filled; return true;
    }
    bool isFull() const { return filled == n * n; }
    // Only inspect the 4 lines through the last move -> O(n).
    bool wins(int r, int c, Symbol s) {
        bool row = true, col = true, diag = true, anti = true;
        for (int i = 0; i < n; ++i) {
            if (grid[r][i]       != s) row  = false;
            if (grid[i][c]       != s) col  = false;
            if (grid[i][i]       != s) diag = false;
            if (grid[i][n-1-i]   != s) anti = false;
        }
        return row || col || (r == c && diag) || (r + c == n - 1 && anti);
    }
};

class Game {
    Board board;
    vector<Player> players;
    int turn = 0;
public:
    Game(int n, Player a, Player b) : board(n), players{a, b} {}
    string move(int r, int c) {                 // "" = continue, "draw", or winner name
        Player& p = players[turn];
        if (!board.place(r, c, p.sym)) return "invalid";
        if (board.wins(r, c, p.sym))  return p.name;
        if (board.isFull())           return "draw";
        turn = 1 - turn;
        return "";
    }
};
```

##### Run it yourself

A scripted game where X takes the top row while O plays the centre and a corner.

```
int main() {
    Game g(3, {"Alice", Symbol::X}, {"Bot", Symbol::O});

    vector<pair<int,int>> script = {{0,0},{1,1},{0,1},{2,2},{0,2}};
    for (auto& mv : script) {
        string r = g.move(mv.first, mv.second);
        cout << "(" << mv.first << "," << mv.second << ") -> "
             << (r.empty() ? "continue" : r) << "\n";
        if (!r.empty() && r != "invalid") break;       // game over
    }
    return 0;
}
```

**Output**
`(0,0) -> continue`
`(1,1) -> continue`
`(0,1) -> continue`
`(2,2) -> continue`
`(0,2) -> Alice`
Notice move three, (0,1): X now owns two of the top row, but `wins()` correctly says no. Walking an interviewer through one nearly-winning move like this is a strong way to close — it shows the check is right, not just that the happy path happens to work.

**Follow-up 1 — "N×N or K-in-a-row."** Board is already parameterised by `n`; make win-length configurable and extract a `WinStrategy`.

**Follow-up 2 — "Add an AI."** Make `Player` abstract with `virtual Move nextMove(const Board&)`; `HumanPlayer` vs `AIPlayer` (minimax). Clean polymorphism.

**Follow-up 3 — "Reuse for Connect-4."** Keep `Board`, swap the `WinStrategy` and drop-to-bottom placement.

Easy

## Design Snake & Ladder

Simple simulation; clean composition + an injectable dice.

##### How to think

**Nouns:** board, cell, snake/ladder (both are just "jumps"), dice, player, game.

**Insight:** a snake and a ladder are the same thing — a jump from one cell to another (ladder if destination is higher, snake if lower). One `map<int,int>` models both.

**What varies?** the dice → inject a `Dice` (Strategy) so you can test with a fixed sequence.

##### Build order — what to type, and in what order

The new idea here is **dependency injection**: the game does not create its own dice, it is handed one. That single change is what makes the whole thing testable, and it is the reason this problem sits at number three rather than number one.

**`Board` first — and collapse two nouns into one.** The obvious modelling is a `Snake` class and a `Ladder` class. Resist it. A snake moves you from cell A to a lower cell B; a ladder moves you from A to a higher B. Same data, same behaviour, opposite sign — so one map `from → to` covers both, and nothing in the code ever needs to ask which it was.

```
unordered_map<int, int> jumps;             // 3 -> 22 is a ladder, 27 -> 5 is a snake
int destination(int pos) const {
    auto it = jumps.find(pos);
    return it == jumps.end() ? pos : it->second;
}
```

**Say the collapse out loud, do not just do it.** "A snake and a ladder are the same thing with a different sign, so I'll model both as a jump" is one of the highest-value sentences in this problem — it is exactly the abstraction instinct the round is scoring. If the interviewer wants them distinguished for display purposes, adding `bool isSnake(int c) { return jumps.at(c) < c; }` takes five seconds and needs no new class.

**`Dice` — make it an interface, not a class.** This is the step everyone skips. The lazy version is a concrete `Dice` with `rand()` inside, and it makes the game **impossible to test**: every run differs, so you can never assert that landing on 27 sends you to 5. Declaring `Dice` as an interface with two implementations costs six extra lines and buys determinism.

```
class Dice {                              // interface
public:
    virtual ~Dice() = default;
    virtual int roll() = 0;
};
class RandomDice   : public Dice { /* production */ };
class ScriptedDice : public Dice { /* tests: replays a fixed list */ };
```

This is the Strategy pattern again, in its smallest possible form — and it is also the answer to "how would you unit-test this?", which is a very common follow-up on any design containing randomness or time.

**`Player` — a struct, three seconds.** A name and a position. No behaviour, so no class ceremony.

**`Game` — take the dice through the constructor.** The whole point of the previous step lands here. `Game` holds `unique_ptr<Dice>` and never writes the word `RandomDice`; whoever constructs the game decides.

```
class Game {
    Board board;
    unique_ptr<Dice> dice;                // <- injected. Game never says "new RandomDice"
    vector<Player> players;
    int turn = 0;
public:
    Game(Board b, unique_ptr<Dice> d, vector<Player> ps)
        : board(move(b)), dice(move(d)), players(move(ps)) {}
    ...
};
```

**`playTurn()` — and the rule people forget.** Roll, move, apply any jump, check the win, pass the turn. The edge case that separates a careful answer from a sloppy one is the **overshoot**: if you are on 97 of 100 and roll a 6, you do not win and you do not move — you forfeit the turn. Hence the `if (next <= board.getSize())` guard rather than an unconditional assignment.

```
string playTurn() {
    Player& p = players[turn];
    int next = p.pos + dice->roll();
    if (next <= board.getSize())            // overshoot -> the whole move is forfeited
        p.pos = board.destination(next);    // apply the jump, if any
    if (p.pos == board.getSize()) return p.name;
    turn = (turn + 1) % players.size();     // % so it works for any number of players
    return "";
}
```

Also note `turn = (turn + 1) % players.size()` rather than the `1 - turn` from Tic-Tac-Toe. Snakes and Ladders takes any number of players, so the modulo generalises where the toggle would not. Choosing the right one of those two is a two-second decision that shows you actually read the requirements.

**Checkpoint.** `Dice` has a virtual destructor. Both implementations mark `roll()` `override`. `Game`'s constructor moves all three members. Compiles.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

class Board {
    int size;
    unordered_map<int, int> jumps;   // cell -> destination (covers snakes AND ladders)
public:
    explicit Board(int size) : size(size) {}
    void addJump(int from, int to) { jumps[from] = to; }
    int destination(int pos) const {
        auto it = jumps.find(pos);
        return it == jumps.end() ? pos : it->second;   // no jump here? stay put
    }
    int getSize() const { return size; }
};

class Dice {                              // an INTERFACE, so the game can be tested
public:
    virtual ~Dice() = default;
    virtual int roll() = 0;
};

class RandomDice : public Dice {          // what production uses
    int faces;
    mt19937 rng{random_device{}()};
public:
    explicit RandomDice(int f = 6) : faces(f) {}
    int roll() override { return (int)(rng() % faces) + 1; }
};

class ScriptedDice : public Dice {        // what tests use: replay a fixed sequence
    vector<int> rolls;
    size_t i = 0;
public:
    explicit ScriptedDice(vector<int> r) : rolls(move(r)) {}
    int roll() override { return rolls[i++ % rolls.size()]; }
};

struct Player { string name; int pos = 0; };

class Game {
    Board board;
    unique_ptr<Dice> dice;                // INJECTED — Game never says "new RandomDice"
    vector<Player> players;
    int turn = 0;
public:
    Game(Board b, unique_ptr<Dice> d, vector<Player> ps)
        : board(move(b)), dice(move(d)), players(move(ps)) {}

    string playTurn() {                   // returns the winner's name, or "" to continue
        Player& p = players[turn];
        int next = p.pos + dice->roll();
        if (next <= board.getSize())      // overshoot the last square? forfeit the move
            p.pos = board.destination(next);
        if (p.pos == board.getSize()) return p.name;
        turn = (turn + 1) % players.size();
        return "";
    }

    // small accessors so a driver can narrate the game
    string currentPlayer() const { return players[turn].name; }
    int positionOf(const string& name) const {
        for (const auto& p : players) if (p.name == name) return p.pos;
        return -1;
    }
};
```

##### Run it yourself

Here is the payoff for making the dice an interface. Because the rolls are scripted, this game plays out **identically every single time** — so you can point at the exact turn where a ladder fires, a snake bites, and a roll overshoots the finish.

```
int main() {
    Board b(30);
    b.addJump(3, 22);        // ladder
    b.addJump(11, 26);       // ladder
    b.addJump(27, 5);        // snake

    Game g(b,
           make_unique<ScriptedDice>(vector<int>{3, 6, 2, 5, 5, 1, 6, 2, 1}),
           { {"Alice"}, {"Bot"} });

    for (int t = 1; t <= 12; ++t) {
        string who    = g.currentPlayer();          // before the roll
        string winner = g.playTurn();
        cout << "turn " << t << ": " << who << " -> " << g.positionOf(who) << "\n";
        if (!winner.empty()) { cout << winner << " wins\n"; break; }
    }
    return 0;
}
```

**Output**
`turn 1: Alice -> 22`  ← rolled 3, landed on the ladder at 3
`turn 2: Bot -> 6`
`turn 3: Alice -> 24`
`turn 4: Bot -> 26`  ← rolled 5 onto 11, ladder to 26
`turn 5: Alice -> 29`
`turn 6: Bot -> 5`  ← rolled 1 onto 27, snake back to 5
`turn 7: Alice -> 29`  ← rolled 6 from 29, overshot 30, forfeited
`turn 8: Bot -> 7`
`turn 9: Alice -> 30`
`Alice wins`
Turns 4, 6 and 7 are the three you should narrate. Swap in `make_unique<RandomDice>()` and the identical `Game` plays a real game — not one line of `Game` changes. That is the entire argument for the interface, demonstrated rather than asserted.

**Follow-up 1 — "Loaded / multiple dice."** Make `Dice` an interface and inject variants.

**Follow-up 2 — "Validate the board."** Reject jumps on the same cell, or on cell 1 / last cell, inside `addJump`.

Easy

## Design a Logging Framework (log4j-style)

Strategy appenders + level filter + Singleton (or Chain of Responsibility).

##### How to think

**Nouns:** logger, log message, level, appender (sink). Level is a fixed ordered set → enum.

**What varies?** *where* logs go (console/file/remote) → **Strategy** (appenders). One global logger → **Singleton**.

**Alternative:** pure **Chain of Responsibility** — chain a handler per level. Use appenders when you fan out to many sinks; use a chain when you route by level.

##### UML

The singleton Logger fans out each message to all its Appenders; Console/File implement the interface.

##### Build order — what to type, and in what order

First problem with real patterns in it: a **Singleton** for the logger and **Strategy** for the output sinks. The order below is deliberately interface-first, and that is the habit worth stealing.

**The level enum — and get the ordering right.** Declare the levels in increasing severity, because that makes filtering a single integer comparison. If you declare them alphabetically or in some arbitrary order, `if (lvl < minLevel)` silently does the wrong thing and it is a miserable bug to spot.

```
enum class Level { DEBUG, INFO, WARN, ERROR };   // ORDER MATTERS: 0 < 1 < 2 < 3
```

Enum class comparison works because the underlying type is `int` and the values ascend. Point at this when you write the filter — "I've ordered these by severity so the level check is just `<`" — because it looks like luck otherwise.

**`Appender` — the interface, before any implementation.** Apply the question: what varies? *Where the log goes.* Console today, file tomorrow, Kafka or CloudWatch the day after. So the sink is the varying thing, and it becomes an interface.

```
class Appender {
public:
    virtual ~Appender() = default;                        // FIRST line, always
    virtual void append(Level, const string& msg) = 0;
};
```

**Why the unnamed `Level` parameter?** Because `ConsoleAppender` does not use it but `FileAppender` might, and the interface has to serve both. Omitting the name is a legitimate C++ way of saying "I take this and deliberately ignore it" — it also silences the unused-parameter warning without a cast.

**The concrete appenders.** Two of them, four lines each. Write `ConsoleAppender` first because it is trivial and gets you a working system; `FileAppender` second because it introduces a member (the `ofstream`) and therefore a constructor.

```
class ConsoleAppender : public Appender {
public: void append(Level, const string& m) override { cout << m << "\n"; }
};
class FileAppender : public Appender {
    ofstream out;                                    // owns the handle; RAII closes it
public:
    explicit FileAppender(const string& path) : out(path, ios::app) {}
    void append(Level, const string& m) override { out << m << "\n"; }
};
```

**Checkpoint.** Both override `append` with the *exact* signature — `Level` then `const string&`. Both carry `override`. The base has a virtual destructor. Neither class is still abstract.

**`Logger` — the singleton, and the fan-out.** Private constructor so nobody can make a second one; a static local inside `instance()` so it is created on first use and destroyed at exit. This is the **Meyers singleton**, and since C++11 the standard guarantees the static initialisation is thread-safe — say that phrase, it is a genuine differentiator.

```
class Logger {
    Level minLevel = Level::INFO;
    vector<shared_ptr<Appender>> appenders;    // shared_ptr: caller may keep a handle too
    mutex m;
    Logger() = default;                        // private -> nobody else can construct one
public:
    static Logger& instance() {
        static Logger only;                    // thread-safe since C++11, lazy, no leak
        return only;                           // return by REFERENCE, never by value
    }
    ...
};
```

Note `shared_ptr` rather than `unique_ptr` for the appenders: ownership is genuinely shared here, because the caller often keeps a handle to an appender to configure or inspect it. That is one of the few places in interview LLD where `shared_ptr` is the honest answer rather than a shrug.

**`log()` — filter, lock, fan out. In that order.** The ordering is the interesting part and worth narrating: check the level *before* taking the lock, so a filtered-out DEBUG call in a hot loop costs one integer comparison instead of a mutex acquisition.

```
void log(Level lvl, const string& msg) {
    if (lvl < minLevel) return;                  // cheap check FIRST — no lock for dropped logs
    lock_guard<mutex> lock(m);                   // RAII: unlocks on every exit path
    for (auto& a : appenders) a->append(lvl, msg);   // fan out to every sink
}
```

**"Why `lock_guard` and not `m.lock()` / `m.unlock()`?"** Because if `append` throws — a full disk, say — the manual version leaves the mutex locked forever and every future log call deadlocks. `lock_guard` unlocks in its destructor, which runs even when an exception unwinds. This is RAII, it is the single most C++ idea in the language, and it is worth one sentence out loud.

**Checkpoint.** Constructor is private, copy constructor and assignment deleted, `instance()` returns a reference. If any of those three is missing, someone can make a second logger.

##### Clean C++

```
#include <bits/stdc++.h>
#include <fstream>
using namespace std;

enum class Level { DEBUG, INFO, WARN, ERROR };

class Appender {                              // Strategy for the output sink
public:
    virtual void append(Level, const string& msg) = 0;
    virtual ~Appender() = default;
};
class ConsoleAppender : public Appender {
public: void append(Level, const string& m) override { cout << m << "\n"; }
};
class FileAppender : public Appender {
    ofstream out;
public:
    FileAppender(const string& path) : out(path, ios::app) {}
    void append(Level, const string& m) override { out << m << "\n"; }
};

class Logger {                               // Singleton
    Level minLevel = Level::INFO;
    vector<shared_ptr<Appender>> appenders;
    mutex m;
    Logger() = default;
public:
    static Logger& instance() { static Logger only; return only; }
    void setLevel(Level l)              { minLevel = l; }
    void addAppender(shared_ptr<Appender> a) { appenders.push_back(move(a)); }
    void log(Level lvl, const string& msg) {
        if (lvl < minLevel) return;          // filter out low-priority logs
        lock_guard<mutex> lock(m);           // thread-safe
        for (auto& a : appenders) a->append(lvl, msg);  // fan out to every sink
    }
};
// Logger::instance().addAppender(make_shared<ConsoleAppender>());
// Logger::instance().log(Level::ERROR, "disk full");
```

##### Run it yourself

The driver does something worth more than the happy path: it adds a **brand new appender that did not exist when `Logger` was written**, in six lines, without touching a single line of `Logger`. That is the open/closed principle demonstrated rather than claimed — and it is a much stronger answer to "what if we need to log somewhere else?" than saying "I'd add a class".

```
class MemoryAppender : public Appender {        // written AFTER Logger. Logger unchanged.
    vector<string> lines;
public:
    void append(Level, const string& m) override { lines.push_back(m); }
    void dump() const {
        for (const auto& l : lines) cout << "  [mem] " << l << "\n";
    }
};

int main() {
    Logger& log = Logger::instance();
    auto mem = make_shared<MemoryAppender>();       // keep a handle to inspect later
    log.addAppender(make_shared<ConsoleAppender>());
    log.addAppender(mem);

    log.setLevel(Level::INFO);
    log.log(Level::DEBUG, "cache warm-up");         // dropped: DEBUG < INFO
    log.log(Level::INFO,  "server started");
    log.log(Level::ERROR, "disk full");

    log.setLevel(Level::ERROR);                     // tighten the filter at runtime
    log.log(Level::WARN,  "retrying");              // dropped now
    log.log(Level::ERROR, "connection lost");

    cout << "-- what the memory appender captured --\n";
    mem->dump();
    return 0;
}
```

**Output**
`server started`
`disk full`
`connection lost`
`-- what the memory appender captured --`
`[mem] server started`
`[mem] disk full`
`[mem] connection lost`
Both sinks received exactly the three messages that survived the filter — the DEBUG and WARN lines never reached either. And `MemoryAppender`, incidentally, is how you would unit-test anything that logs.

**Follow-up 1 — "Async logging."** Push messages onto a thread-safe queue; a background thread drains to appenders (Producer–Consumer).

**Follow-up 2 — "Custom format/timestamps."** A `Formatter` strategy applied before append.

EasyClassic

## Design a Vending Machine

The canonical **State pattern** problem — learn this FSM shape once, reuse for ATM/orders.

##### Clarify

Coins in, product out, change back. Handle insufficient funds, sold-out, cancel/refund. Operator restocks.

##### How to think — the key realisation

**Nouns:** machine, product, coin/money → classes + an inventory map.

**Verbs:** insertMoney, selectProduct, dispense, cancel — these are the **events**.

**The insight:** the *same event* does different things depending on the machine's **mode** — inserting money in Idle vs while Dispensing. That's the trigger for the **State pattern**: make each mode a class implementing the same event interface. This replaces a giant `if(state==...)` block.

##### State machine diagram

```
   ┌────────┐  insertMoney   ┌────────────┐  select(valid)  ┌──────────────┐
   │  Idle  │───────────────▶│  HasMoney  │────────────────▶│  Dispensing  │
   └────────┘                └────────────┘                 └──────────────┘
        ▲                     │      │  cancel (refund)             │
        │                     │      └──────────────────────────────┤
        └─────────────────────┴─── dispense done / refund ──────────┘
```

**Each state is a class** implementing the State interface: `insertMoney`, `selectProduct`, `dispense`, `cancel`. The machine holds a pointer to the current state and forwards every event to it.

##### UML → code

|  |  |  |
| --- | --- | --- |
| «interface» State | → | `class State { virtual … = 0; };` |
| each state box | → | `class IdleState : public State {…}` etc. |
| machine holds current state | → | `shared_ptr<State> state;` + `setState()` |
| inventory (product → stock) | → | `unordered_map<string, Product>` |

##### Build order — what to type, and in what order

This is the first design where the **order of typing is genuinely awkward**, because the State classes and the machine refer to each other in a cycle. Resolving that cycle cleanly is the skill this problem teaches, and it is the reason a forward declaration finally appears.

**The product struct.** Name, price, quantity. Nothing depends on it, so it is free to write first.

```
struct Product { string name; int price; int qty; };
```

**Break the cycle with a forward declaration.** Here is the problem: `State`'s methods take a `VendingMachine&`, and `VendingMachine` holds a `State`. Each needs the other. The dependency rule from Phase 5½ cannot be satisfied — so you use the one legal escape hatch.

```
class VendingMachine;      // forward declaration: "this name is a class, details later"
```

**Why this is enough.** `State` only ever mentions `VendingMachine&` — a *reference*. The compiler can lay out a reference without knowing the class's size or members; it just needs to know the name is a type. Had `State` held a `VendingMachine` by value, no forward declaration would save you. That distinction — references and pointers need only a name, values need the full definition — is the whole reason forward declarations exist, and it is a nice thing to be able to explain.

**The `State` interface — one method per event.** List the things a user can do: insert money, select, dispense, cancel. Every one becomes a pure virtual. The machine will forward all four blindly.

```
class State {
public:
    virtual ~State() = default;
    virtual void insertMoney(VendingMachine&, int) = 0;
    virtual void selectProduct(VendingMachine&, const string&) = 0;
    virtual void dispense(VendingMachine&) = 0;
    virtual void cancel(VendingMachine&) = 0;
};
```

Every state must implement all four even when three of them are errors — and that is the point. "Insert money while dispensing" is not a special case buried in an `if`; it is a one-line method on `DispensingState` that prints "please wait". The illegal transitions get documented by the type system instead of hiding in conditionals.

**`VendingMachine` — and notice what is *not* in it.** There is no `if (mode == HAS_MONEY)` anywhere. Every event method is one line that forwards to whatever state is current. That absence *is* the State pattern.

```
void insertMoney(int amt)           { state->insertMoney(*this, amt); }
void selectProduct(const string& n) { state->selectProduct(*this, n); }
void dispense()                     { state->dispense(*this); }
void cancel()                       { state->cancel(*this); }
```

**Contrast this with the version you would write without the pattern** — a `Mode` enum and a four-way `switch` inside every one of those four methods. Sixteen branches, all of which must be kept consistent, and adding a fifth state means finding and editing all four switches. Say that comparison aloud: "the enum version needs sixteen branches and a fifth state touches every method; this version needs one new class and touches nothing." That sentence is the answer they are listening for.

**The state classes — declare them, define the transitions later.** Here is the second cycle: `IdleState::insertMoney` must construct a `HasMoneyState`, which is declared below it. So declare all three classes with the transition bodies left out, then write those bodies after all three exist.

```
class IdleState : public State {
public:
    void insertMoney(VendingMachine& m, int amt) override;              // body comes later
    void selectProduct(VendingMachine&, const string&) override { cout << "Insert money first\n"; }
    void dispense(VendingMachine&) override { cout << "Nothing selected\n"; }
    void cancel(VendingMachine&) override {}
};
// ... HasMoneyState, DispensingState, same shape ...

// now that all three names exist, write the bodies that cross between them:
void IdleState::insertMoney(VendingMachine& m, int amt) {
    m.bal() += amt;
    m.setState(make_shared<HasMoneyState>());       // the transition
}
```

The rule of thumb: **methods that do not transition get inline bodies; methods that do transition get declared now and defined after every state class exists.** Sort them that way as you type and the cycle stops being a problem.

**Checkpoint.** All three states implement all four pure virtuals. Every out-of-line body is defined exactly once. `VendingMachine`'s constructor is also out-of-line, because it constructs an `IdleState`.

**Trace one full cycle before you stop.** Do not hand the design over untested — walk the interviewer along the arrows: Idle → insert 20 → HasMoney → select (too cheap, stays HasMoney) → insert 10 → select → Dispensing → item plus change → Idle. Then walk one error path, usually cancel-and-refund. Two traces take ninety seconds and they are what makes a state machine feel finished.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

struct Product { string name; int price; int qty; };

class VendingMachine;                      // forward declaration

class State {                              // the State interface
public:
    virtual void insertMoney(VendingMachine&, int) = 0;
    virtual void selectProduct(VendingMachine&, const string&) = 0;
    virtual void dispense(VendingMachine&) = 0;
    virtual void cancel(VendingMachine&) = 0;
    virtual ~State() = default;
};

class VendingMachine {
    unordered_map<string, Product> inventory;
    int    balance = 0;                    // money inserted so far
    string selected;
    shared_ptr<State> state;                // current mode
public:
    VendingMachine();                      // starts Idle (defined below)
    void setState(shared_ptr<State> s) { state = move(s); }
    void addProduct(const string& n, int price, int qty) { inventory[n] = {n, price, qty}; }

    // forward every event to the current state — the machine itself has no if/else on mode
    void insertMoney(int amt)          { state->insertMoney(*this, amt); }
    void selectProduct(const string& n){ state->selectProduct(*this, n); }
    void dispense()                    { state->dispense(*this); }
    void cancel()                      { state->cancel(*this); }

    // small helpers the states use
    int&    bal()      { return balance; }
    string& sel()      { return selected; }
    bool hasStock(const string& n) { return inventory.count(n) && inventory[n].qty > 0; }
    int  price(const string& n)    { return inventory[n].price; }
    void reduceStock(const string& n) { inventory[n].qty--; }
};

class IdleState : public State {
public:
    void insertMoney(VendingMachine& m, int amt) override;                 // -> HasMoney
    void selectProduct(VendingMachine&, const string&) override { cout << "Insert money first\n"; }
    void dispense(VendingMachine&) override { cout << "Nothing selected\n"; }
    void cancel(VendingMachine&) override {}
};
class HasMoneyState : public State {
public:
    void insertMoney(VendingMachine& m, int amt) override { m.bal() += amt; }   // accumulate
    void selectProduct(VendingMachine& m, const string& n) override;            // -> Dispensing
    void dispense(VendingMachine&) override { cout << "Select a product\n"; }
    void cancel(VendingMachine& m) override {
        cout << "Refund " << m.bal() << "\n"; m.bal() = 0;
        m.setState(make_shared<IdleState>());
    }
};
class DispensingState : public State {
public:
    void insertMoney(VendingMachine&, int) override { cout << "Please wait\n"; }
    void selectProduct(VendingMachine&, const string&) override {}
    void dispense(VendingMachine& m) override;                              // item + change -> Idle
    void cancel(VendingMachine&) override { cout << "Cannot cancel now\n"; }
};

VendingMachine::VendingMachine() { state = make_shared<IdleState>(); }

void IdleState::insertMoney(VendingMachine& m, int amt) {
    m.bal() += amt;
    m.setState(make_shared<HasMoneyState>());          // transition
}
void HasMoneyState::selectProduct(VendingMachine& m, const string& n) {
    if (!m.hasStock(n))          { cout << "Sold out\n"; return; }
    if (m.bal() < m.price(n))     { cout << "Insufficient funds\n"; return; }
    m.sel() = n;
    m.setState(make_shared<DispensingState>());
    m.dispense();
}
void DispensingState::dispense(VendingMachine& m) {
    int change = m.bal() - m.price(m.sel());
    m.reduceStock(m.sel());
    cout << "Dispensed " << m.sel() << ", change " << change << "\n";
    m.bal() = 0; m.sel().clear();
    m.setState(make_shared<IdleState>());              // back to start
}
```

##### Run it yourself

This driver walks every transition *and* every rejection — buying too cheap, cancelling for a refund, and hitting a sold-out slot. Each output line is produced by a different state, which is exactly what you want to be able to point at.

```
int main() {
    VendingMachine vm;
    vm.addProduct("Coke",  25, 2);
    vm.addProduct("Chips", 30, 1);

    vm.selectProduct("Coke");     // Idle rejects: no money yet
    vm.insertMoney(20);           // Idle -> HasMoney
    vm.selectProduct("Coke");     // HasMoney rejects: 20 < 25
    vm.insertMoney(10);           // balance now 30
    vm.selectProduct("Coke");     // -> Dispensing -> item + change -> Idle

    vm.insertMoney(50);           // Idle -> HasMoney
    vm.cancel();                  // refund, -> Idle

    vm.insertMoney(30);
    vm.selectProduct("Chips");    // last one, dispensed with no change

    vm.insertMoney(30);
    vm.selectProduct("Chips");    // sold out now
    vm.cancel();                  // get the money back
    return 0;
}
```

**Output**
`Insert money first`  ← IdleState
`Insufficient funds`  ← HasMoneyState
`Dispensed Coke, change 5`  ← DispensingState, then back to Idle
`Refund 50`  ← HasMoneyState::cancel
`Dispensed Chips, change 0`
`Sold out`  ← stock check, machine stays in HasMoney
`Refund 30`
Seven lines, five of them produced by a different state object. Nowhere in the program is there a single `if` testing "what mode am I in" — that is the sentence to end on.

**Why this is better than a switch:** without State you'd repeat `if(mode==IDLE)…else if(mode==HAS_MONEY)…` in *every* method. Here each mode's rules live in one class and transitions are explicit — clean SRP + OCP.

**Follow-up 1 — "Add card payments."** Payment becomes a **Strategy** (`CoinPayment`/`CardPayment`) used inside `HasMoneyState`; the states are unchanged.

**Follow-up 2 — "Can't make exact change."** Add a `ChangeDispenser` tracking coin counts (greedy/DP); if it can't form the change, refuse before dispensing and refund.

**Follow-up 3 — "Concurrency."** A real machine is single-user; if simulated concurrently, guard `balance`/inventory with a mutex.

EasyClassic

## Design a Parking Lot

The most common LLD prompt of all. We'll go slow here — it's the template for everything.

##### Clarify first

Multiple floors? **Yes.** Spot sizes **Motorcycle / Compact / Large.** Can a small vehicle use a bigger spot? **Yes, not vice-versa.** Pricing **hourly, varies by spot.** Concurrency? **Mention it.** Out of scope: reservations, plate OCR, real DB.

##### How to think (nouns → verbs → what varies)

**Nouns:** parking lot, floor, spot, vehicle, ticket → 5 classes. Spot *size* and vehicle *type* are closed sets → 2 enums.

**Verbs:** park, unpark/pay, find a spot → methods on ParkingLot.

**is-a:** Car / Motorcycle / Truck **are** Vehicles → inheritance. **has-a:** Lot **owns** Floors (◆), Floor **groups** Spots (◇). Ticket **knows** a Vehicle and a Spot (association).

**What varies?** (a) which spot we pick — *selection could be nearest / random / by size* → **Strategy**. (b) how we price — *hourly / flat / weekend* → **Strategy**. Only one instance of the lot → **Singleton**.

##### UML class diagram

Structure: the lot owns floors, floors have spots; a ticket just refers to a vehicle and a spot; concrete vehicles inherit Vehicle.

Behaviour: the lot delegates "which spot?" and "what price?" to swappable strategies (Open/Closed).

##### UML → code (the rows that matter here)

|  |  |  |
| --- | --- | --- |
| SpotType «enum» | → | `enum class SpotType {...};` |
| Vehicle «abstract» + Car ──▷ Vehicle | → | `class Vehicle{...virtual};` + `class Car:public Vehicle` |
| ParkingLot ◆── Floor (1→\*) | → | `vector<shared_ptr<ParkingFloor>> floors;` |
| holds SpotStrategy / FeeStrategy | → | `unique_ptr<SpotStrategy> parkStrategy;` |
| Ticket ─── Vehicle, Spot | → | `shared_ptr<Vehicle> vehicle; shared_ptr<ParkingSpot> spot;` |

##### Build order — what to type, and in what order

The famous one, and the first design big enough that typing it in the wrong order genuinely costs you the interview. Eleven types. Follow the ladder and every one of them compiles the moment it is written.

| # | Type | Bucket | Why it can be written now |
| --- | --- | --- | --- |
| 1 | `VehicleType`, `SpotType` | Enums | Depend on nothing |
| 2 | `Vehicle` + 3 subclasses | Entities | Needs only `VehicleType` |
| 3 | `ParkingSpot` | Entity | Needs `SpotType`, `VehiclePtr` |
| 4 | `SpotStrategy` + `NearestFirst` | Interface + impl | Needs `SpotPtr` |
| 5 | `FeeStrategy` + `HourlyFee` | Interface + impl | Needs `SpotType` |
| 6 | `Ticket` | Value/record | Needs vehicle + spot |
| 7 | `ParkingFloor` | Container | Needs `SpotPtr` |
| 8 | `ParkingLot` | Service | Needs literally everything above |
| 9 | `main()` | Driver | — |

**Two enums, and resist merging them.** `VehicleType` and `SpotType` look near-identical and the temptation to use one enum for both is strong. Do not: a motorcycle can park in a compact spot, so the sets are related but not equal, and conflating them makes the fit rule impossible to express. Keeping them separate is what lets `canFit` exist at all.

```
enum class VehicleType { Motorcycle, Car, Truck };
enum class SpotType    { Motorcycle, Compact, Large };
```

**Vehicles — base class plus three one-liner subclasses.** The subclasses add no data and no behaviour; they exist so the type is fixed at construction and so future per-type behaviour has somewhere to live. Base gets a **virtual destructor** because you will hold these through `shared_ptr<Vehicle>`.

If the interviewer asks "why subclass at all when the enum already says what it is?" — that is a fair challenge, and the honest answer is: "today it buys nothing; I've done it so that truck-specific behaviour has a home. If you'd rather, drop the subclasses and keep the enum." Being willing to defend *and* retract a decision reads as senior.

**`ParkingSpot` — and the one method that matters.** Everything else on this class is bookkeeping; `canFit` is the design. It encodes "a spot can hold anything its own size or smaller" without a nested table.

```
bool canFit(VehicleType v) const {
    if (v == VehicleType::Motorcycle) return true;                 // fits anywhere
    if (v == VehicleType::Car)        return type != SpotType::Motorcycle;
    return type == SpotType::Large;                                // truck needs Large
}
```

**Put the fit rule on the spot, not in the lot.** The instinct is to write this logic inside `park()` as a chain of ifs. Pushing it onto `ParkingSpot` means the lot never asks "what kind of spot are you?" — it asks "can you take this?" That is *tell, don't ask*, and it is the difference between an object model and a struct with functions beside it.

**Checkpoint 1.** Enums, vehicles and spots all compile. Virtual destructor on `Vehicle`. Nothing above references anything below.

**Both strategies, interface first.** Two independent things vary: *which spot you pick* and *what you charge*. Two separate interfaces, because a lot might want nearest-first with flat pricing, or best-fit with hourly. Bundling them into one "PolicyStrategy" would force every combination to be its own class — the classic mistake, and worth naming if the interviewer proposes it.

```
class SpotStrategy {                     // WHERE to park
public:
    virtual ~SpotStrategy() = default;
    virtual SpotPtr findSpot(vector<SpotPtr>& spots, VehicleType v) = 0;
};
class FeeStrategy {                      // WHAT to charge
public:
    virtual ~FeeStrategy() = default;
    virtual Money fee(SpotType t, long long minutes) = 0;
};
```

Now the concrete ones. `NearestFirst` is a linear scan; `HourlyFee` rounds *up* via `(minutes + 59) / 60`, which is the integer-ceiling trick and exactly how real car parks bill. Mention the rounding direction — it is a business rule hiding in an arithmetic expression, and noticing it is the kind of care the round rewards.

**Checkpoint 2.** Both concrete strategies implement their interface's single method with a matching signature. Both are non-abstract.

**`Ticket`, then `ParkingFloor`.** Ticket is a plain record — id, vehicle, spot, entry time — so it is a `struct`. Floor owns its spots. Neither has interesting behaviour, which is the point: write them fast and keep your time for the lot.

**`ParkingLot` — the service, written last because it needs everything.** Type the fields, then the constructor wiring the default strategies, then `park()`, then `unpark()`. `park()` is the method they are actually watching you write:

```
TicketPtr park(VehiclePtr v) {
    lock_guard<mutex> lock(mtx);                        // two cars can't claim one spot
    for (auto& floor : floors) {
        SpotPtr spot = parkStrategy->findSpot(floor->getSpots(), v->getType());
        if (spot) {
            spot->assign(v);
            auto t = make_shared<Ticket>();
            t->id = "T" + to_string(++ticketSeq);
            t->vehicle = v; t->spot = spot;
            t->entry = chrono::steady_clock::now();
            return t;
        }
    }
    return nullptr;                                     // lot full
}
```

**Three decisions to narrate while typing this.** The lock, because "find a free spot then take it" is a read-then-write race and two threads can both find spot A. `steady_clock` rather than `system_clock`, because billing must not break when NTP adjusts the wall clock backwards. And returning `nullptr` for a full lot rather than throwing, because a full car park is an expected Tuesday, not an exceptional condition.

**Checkpoint 3.** The lot holds strategies as *interface* pointers, never concrete ones. Constructor is private if you went singleton. Every path through `park()` returns.

**The one shortcut to make if you are running out of time:** write `ParkingSpot`, one strategy interface, and `park()`. Say "floors and pricing follow the same shape, let me sketch the signatures". You will be judged on `canFit` and `park()`; nobody has ever failed this question for not writing `ParkingFloor`.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;
using Money = int;

enum class VehicleType { Motorcycle, Car, Truck };
enum class SpotType    { Motorcycle, Compact, Large };

// ---------- Vehicles (inheritance) ----------
class Vehicle {
    string      plate;
    VehicleType type;
public:
    Vehicle(string p, VehicleType t) : plate(move(p)), type(t) {}
    VehicleType getType() const { return type; }
    virtual ~Vehicle() = default;
};
class Car        : public Vehicle { public: Car(string p)        : Vehicle(move(p), VehicleType::Car){} };
class Motorcycle : public Vehicle { public: Motorcycle(string p) : Vehicle(move(p), VehicleType::Motorcycle){} };
class Truck      : public Vehicle { public: Truck(string p)      : Vehicle(move(p), VehicleType::Truck){} };
using VehiclePtr = shared_ptr<Vehicle>;

// ---------- Spot ----------
class ParkingSpot {
    string      id;
    SpotType    type;
    bool        free = true;
    VehiclePtr  parked;
public:
    ParkingSpot(string id, SpotType t) : id(move(id)), type(t) {}
    bool isFree()     const { return free; }
    SpotType getType()const { return type; }
    const string& getId() const { return id; }

    // A vehicle fits if the spot is at least as big as it needs.
    bool canFit(VehicleType v) const {
        if (v == VehicleType::Motorcycle) return true;                 // fits any spot
        if (v == VehicleType::Car)        return type != SpotType::Motorcycle;
        return type == SpotType::Large;                                // truck needs Large
    }
    void assign(VehiclePtr v) { parked = move(v); free = false; }
    void release()            { parked.reset();   free = true;  }
};
using SpotPtr = shared_ptr<ParkingSpot>;
```

**Output**
`car -> ticket T1`
`truck -> ticket T2`  ← skipped the Compact, took the Large — `canFit` working
`car2 -> REJECTED (lot full)`
`fee for 2h30m in a Compact = 60`  ← 20/hr, rounded *up* to 3 hours
`car3 -> ticket T3`  ← the released spot got reused
The line to point at is the truck: it was offered the Compact spot first and refused it. That single output proves the fit rule lives on the spot rather than in a chain of ifs inside `park()`.

**Note the ugly line in the driver:** `car->entry -= chrono::minutes(150)`. Reaching into a ticket to fake the clock is a test smell, and the reason it is needed is that `ParkingLot` calls `steady_clock::now()` directly. The proper fix is the same one Q3 applied to the dice — inject a `Clock` interface with a `RealClock` and a `FakeClock`. If an interviewer asks how you would test billing, that is the answer, and it lands much better than "I'd wait an hour".

```
// ---------- Strategy: pick a spot (Open/Closed) ----------
class SpotStrategy {
public:
    virtual SpotPtr findSpot(vector<SpotPtr>& spots, VehicleType v) = 0;
    virtual ~SpotStrategy() = default;
};
class NearestFirst : public SpotStrategy {
public:
    SpotPtr findSpot(vector<SpotPtr>& spots, VehicleType v) override {
        for (auto& s : spots)
            if (s->isFree() && s->canFit(v)) return s;   // first free spot that fits
        return nullptr;
    }
};

// ---------- Strategy: pricing ----------
class FeeStrategy {
public:
    virtual Money fee(SpotType t, long long minutes) = 0;
    virtual ~FeeStrategy() = default;
};
class HourlyFee : public FeeStrategy {
public:
    Money fee(SpotType t, long long minutes) override {
        Money rate = (t == SpotType::Large ? 30 : t == SpotType::Compact ? 20 : 10);
        long long hours = (minutes + 59) / 60;          // round up to the next hour
        return rate * (Money)hours;
    }
};

// ---------- Ticket ----------
struct Ticket {
    string     id;
    VehiclePtr vehicle;
    SpotPtr    spot;
    chrono::steady_clock::time_point entry;
};
using TicketPtr = shared_ptr<Ticket>;

// ---------- Floor ----------
class ParkingFloor {
    int             number;
    vector<SpotPtr> spots;
public:
    ParkingFloor(int n) : number(n) {}
    void addSpot(SpotPtr s)      { spots.push_back(move(s)); }
    vector<SpotPtr>& getSpots()  { return spots; }
};
using FloorPtr = shared_ptr<ParkingFloor>;
```

```
// ---------- ParkingLot (Singleton + injected strategies) ----------
class ParkingLot {
    vector<FloorPtr>        floors;
    unique_ptr<SpotStrategy> parkStrategy;
    unique_ptr<FeeStrategy>  feeStrategy;
    mutex                   mtx;            // guards concurrent parking
    int                     ticketSeq = 0;

    ParkingLot()
      : parkStrategy(make_unique<NearestFirst>()),
        feeStrategy(make_unique<HourlyFee>()) {}
public:
    static ParkingLot& instance() { static ParkingLot lot; return lot; }
    void addFloor(FloorPtr f) { floors.push_back(move(f)); }

    TicketPtr park(VehiclePtr v) {
        lock_guard<mutex> lock(mtx);                 // two cars can't grab one spot
        for (auto& floor : floors) {
            SpotPtr spot = parkStrategy->findSpot(floor->getSpots(), v->getType());
            if (spot) {
                spot->assign(v);
                auto t     = make_shared<Ticket>();
                t->id      = "T" + to_string(++ticketSeq);
                t->vehicle = v;
                t->spot    = spot;
                t->entry   = chrono::steady_clock::now();
                return t;
            }
        }
        return nullptr;                              // lot full
    }

    Money unpark(const TicketPtr& t) {
        lock_guard<mutex> lock(mtx);
        auto mins = chrono::duration_cast<chrono::minutes>(
                        chrono::steady_clock::now() - t->entry).count();
        Money fee = feeStrategy->fee(t->spot->getType(), mins);
        t->spot->release();
        return fee;
    }
};

// ---------- happy path ----------
int main() {
    auto& lot   = ParkingLot::instance();
    auto  floor = make_shared<ParkingFloor>(1);
    floor->addSpot(make_shared<ParkingSpot>("1-A1", SpotType::Compact));
    floor->addSpot(make_shared<ParkingSpot>("1-A2", SpotType::Large));
    lot.addFloor(floor);

    auto car = lot.park(make_shared<Car>("KA-01-1234"));       // Compact fits -> 1-A1
    cout << "car   -> ticket " << (car ? car->id : "REJECTED") << "\n";

    auto truck = lot.park(make_shared<Truck>("KA-05-9999"));   // needs Large  -> 1-A2
    cout << "truck -> ticket " << (truck ? truck->id : "REJECTED") << "\n";

    auto second = lot.park(make_shared<Car>("KA-02-2222"));    // nothing left that fits
    cout << "car2  -> " << (second ? second->id : "REJECTED (lot full)") << "\n";

    car->entry -= chrono::minutes(150);                        // pretend 2h30m elapsed
    cout << "fee for 2h30m in a Compact = " << lot.unpark(car) << "\n";

    auto third = lot.park(make_shared<Car>("KA-03-3333"));     // 1-A1 is free again
    cout << "car3  -> ticket " << (third ? third->id : "REJECTED") << "\n";
}
```

**Follow-up 1 — "Add EV spots with charging."** New `SpotType::Electric` (or a capability flag); `findSpot` already generalises, so `park()` is untouched. That's the Open/Closed payoff of the Strategy.

**Follow-up 2 — "Change pricing to flat/day-pass."** Write a new `FeeStrategy` and call `setFeeStrategy(...)`. Nothing else changes — exactly why we split pricing out.

**Follow-up 3 — "1000 cars enter at once — still correct?"** The `mutex` serialises allocation so no double-assignment. For throughput: per-floor locks, or keep a count of free spots per type for an O(1) "is there room?" check before scanning.

**Follow-up 4 — "How would you test it?"** Unit-test the `canFit` matrix, "full lot returns null", fee rounding at 61 minutes, and a threaded test parking N cars and asserting N distinct spots.

MediumClassic

## Design an LRU Cache

Half data-structure, half design. Must be O(1) get & put.

##### Clarify

Fixed capacity. `get(key)` and `put(key,value)` both O(1). When full, evict the **least-recently-used** entry.

##### How to think — why two data structures

**Requirement 1:** O(1) lookup by key → a **hash map**.

**Requirement 2:** O(1) "move this to most-recent" and O(1) "drop the least-recent" → a **doubly linked list** (you can splice a node out and re-insert at the front in O(1) if you have a pointer to it).

**Combine them:** the map stores `key → node*`; the list stores usage order (front = most recent, back = least recent). On access: unlink the node and move it to the front. On overflow: delete the back node and erase its key.

**Trick:** use two dummy **sentinel** nodes (head, tail) so you never special-case the ends.

##### Diagram (structure, not classes)

```
map: key ─────────────┐  (points straight to the node)
                      ▼
head ⇄ [MRU] ⇄ [ .. ] ⇄ [LRU] ⇄ tail        (doubly linked list = usage order)
   ▲ evict from here is O(1) ─────────┘ (tail->prev)
```

##### Build order — what to type, and in what order

Different in kind from every other problem here: there is no domain, no nouns, no patterns. The *complexity contract* — both operations O(1) — is the entire specification, and it dictates the data structures before you write a line. This is the LLD problem that feels most like DSA, which should make it your easiest.

**Derive the design from the contract, out loud, before typing.** "get must be O(1), so I need a hash map. I also need to know which entry is least recently used and to move an entry to the front in O(1) — a hash map can't order things and an array can't reorder in O(1), but a doubly linked list can splice a node out and to the front in constant time *if I already have the node*. So: a hash map from key to **node pointer**, plus a doubly linked list. Two structures, each covering the other's weakness." Say that and the code is a formality — and if you run out of time having said it, you have still largely passed.

**The node, and why `key` lives inside it.** Node holds key, value, and both links. Storing the **key** in the node looks redundant — the map already knows it — but on eviction you find the victim node via `tail->prev` and then must erase it from the map, and for that you need its key. Without this field eviction is impossible in O(1).

```
struct Node {
    K key; V val;                       // key is here for EVICTION, not for lookup
    Node *prev = nullptr, *next = nullptr;
    Node(K k, V v) : key(k), val(v) {}
};
```

This is the single most common thing people miss on this question, and the interviewer is watching for it. If you catch it while typing — "I'll keep the key in the node so I can erase from the map when I evict" — that one sentence does a lot of work.

**Sentinel head and tail — type these before any logic.** Two dummy nodes that always exist, with `head->next` = most recently used and `tail->prev` = least recently used. They are pure convenience and they earn their keep immediately: with sentinels, `unlink` and `pushFront` never test for null, because every real node is guaranteed to have a neighbour on both sides.

```
LRUCache(int cap) : capacity(cap) {
    head = new Node(K{}, V{});          // dummies, never hold real data
    tail = new Node(K{}, V{});
    head->next = tail; tail->prev = head;
}
```

Without sentinels every operation needs "is this the first node? is it the last? is the list empty?" — three branches each, all easy to get wrong under pressure. With them, zero. Writing the two-line sentinel setup first is how you avoid a whole class of bugs.

**The two list helpers — four lines that everything else calls.** Write these before `get` or `put`, because both call them and neither is understandable until these exist.

```
void unlink(Node* n) {                        // splice n out
    n->prev->next = n->next;
    n->next->prev = n->prev;
}
void pushFront(Node* n) {                     // splice n in, just after head
    n->next = head->next;  n->prev = head;
    head->next->prev = n;  head->next = n;
}
```

Get the order right in `pushFront`: set the new node's links *first*, then repoint the old neighbour, then `head` last. Repoint `head->next` too early and you have lost the pointer you still need. Say "I'll set the new node's pointers before touching head's" as you write it — it shows you know where the trap is.

**Checkpoint.** Draw three nodes on the whiteboard and trace `unlink` on the middle one, then `pushFront`. Ten seconds, and it catches the reversed assignment that otherwise silently corrupts the list.

**`get` — miss, then hit-and-promote.** Handle the miss first and return early; then the hit path is three lines with no nesting. Note the promotion is `unlink` followed by `pushFront` — a read counts as a use, which is the whole idea of LRU and a thing people forget.

**`put` — three cases, in this order.** Update-existing first (early return, no eviction possible), then evict-if-full, then insert. Getting the order wrong — evicting before checking whether the key already exists — throws away a live entry to make room for a key that needed no room.

```
void put(const K& key, const V& value) {
    auto it = map.find(key);
    if (it != map.end()) {                     // 1. update: no eviction possible
        it->second->val = value;
        unlink(it->second); pushFront(it->second);
        return;
    }
    if ((int)map.size() == capacity) {         // 2. evict the LRU
        Node* lru = tail->prev;
        unlink(lru); map.erase(lru->key); delete lru;   // <- needs Node::key
    }
    Node* n = new Node(key, value);            // 3. insert as MRU
    pushFront(n); map[key] = n;
}
```

**Every insert must touch both structures, always.** The bug that ships is a path that updates the list but not the map, or frees a node without erasing its key — leaving a dangling pointer that crashes on the next `get`. Whenever you type `delete`, look for the matching `map.erase` on the line above it.

**The destructor.** You called `new`, so you must call `delete`. Walk from head and free everything including both sentinels. If you would rather not manage raw memory, `list<pair<K,V>>` plus `unordered_map<K, list::iterator>` and `splice()` gives the same O(1) with no manual deletes — mention that you know it, then write the explicit version anyway, because the explicit version is what demonstrates you understand the mechanism.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

template <typename K, typename V>
class LRUCache {
    struct Node {
        K key; V val;
        Node *prev = nullptr, *next = nullptr;
        Node(K k, V v) : key(k), val(v) {}
    };
    int capacity;
    unordered_map<K, Node*> map;    // key -> node, for O(1) lookup
    Node *head, *tail;             // sentinels: head->next = MRU, tail->prev = LRU

    void unlink(Node* n)   { n->prev->next = n->next; n->next->prev = n->prev; }
    void pushFront(Node* n){ n->next = head->next; n->prev = head;
                             head->next->prev = n; head->next = n; }
public:
    LRUCache(int cap) : capacity(cap) {
        head = new Node(K{}, V{});
        tail = new Node(K{}, V{});
        head->next = tail; tail->prev = head;
    }
    ~LRUCache() { for (Node* c = head; c; ) { Node* nx = c->next; delete c; c = nx; } }

    bool get(const K& key, V& out) {
        auto it = map.find(key);
        if (it == map.end()) return false;      // miss
        Node* n = it->second;
        unlink(n); pushFront(n);                // mark most-recently-used
        out = n->val;
        return true;
    }
    void put(const K& key, const V& value) {
        auto it = map.find(key);
        if (it != map.end()) {                  // update existing
            it->second->val = value;
            unlink(it->second); pushFront(it->second);
            return;
        }
        if ((int)map.size() == capacity) {      // evict LRU (node before tail)
            Node* lru = tail->prev;
            unlink(lru); map.erase(lru->key); delete lru;
        }
        Node* n = new Node(key, value);
        pushFront(n); map[key] = n;
    }
};
```

##### Run it yourself

The classic four-step trace: fill it, touch the older key so it stops being the victim, overflow it, and confirm the *right* key got evicted.

```
int main() {
    LRUCache<int, string> cache(2);
    string v;
    auto show = [&](int k) {
        cout << "get(" << k << ") = " << (cache.get(k, v) ? v : string("MISS")) << "\n";
    };

    cache.put(1, "one");
    cache.put(2, "two");        // cache: [2, 1]   (front = most recent)
    show(1);                    // hit, and 1 is promoted -> [1, 2]

    cache.put(3, "three");      // full: evicts the LRU, which is now 2 (not 1)
    show(2);                    // MISS — evicted
    show(1);                    // still here, because get() promoted it
    show(3);

    cache.put(1, "ONE");        // update in place, no eviction
    show(1);
    return 0;
}
```

**Output**
`get(1) = one`
`get(2) = MISS`
`get(1) = one`
`get(3) = three`
`get(1) = ONE`
The second line is the whole test. Key 2 was inserted *after* key 1, so a naive FIFO cache would have evicted 1. It evicted 2 instead — because the `get(1)` promoted 1 to the front. That single line is the difference between LRU and a queue, and it is what you should ask the interviewer to look at.

**Complexity:** get & put are O(1); space O(capacity). Note even `get` mutates order, so it isn't a "read-only" op — matters for thread-safety.

**Follow-up 1 — "Thread-safe."** Wrap both ops in a `mutex` (coarse) or shard by key hash for throughput. Point out `get` needs the lock too because it reorders.

**Follow-up 2 — "Add TTL/expiry."** Store an expiry timestamp per node; treat expired as a miss and evict lazily, plus a background sweeper.

**Follow-up 3 — "LFU instead?"** Different structure: buckets keyed by frequency (freq → DLL) with a min-frequency pointer for O(1).

**Follow-up 4 — "Why not std::list?"** You can — `list::splice` is O(1). Hand-rolling shows you understand the invariant; mention both.

Medium

## Design a Library Management System

The "book vs copy" modeling insight + Observer for reservations.

##### Clarify

Members borrow physical **copies** of a **title** (many copies each). Borrow limit, due dates, fines, reservations/waitlist, search.

##### How to think — the crux

**The key modeling decision:** separate the abstract `Book` (title/author/ISBN — one per title) from the physical `BookItem` (barcode/status — one per copy). Interviewers look for exactly this. A member borrows a *BookItem*, not a *Book*.

**Verbs:** checkout, checkin, reserve, search, computeFine.

**What varies?** fines → **Strategy**. "Tell the next person when a reserved book returns" → **Observer**.

##### UML

The library owns physical BookItems; many copies point to one Book title; the waitlist notifies Members (Observer).

##### Build order — what to type, and in what order

The design here turns on **one modelling decision**, and everything else follows from it. Get that decision right in the first two minutes and the rest is typing.

**The insight: a book and a copy of a book are two different things.** "Introduction to Algorithms" is a *title* — it has an ISBN, an author, a blurb, and there is exactly one of it. The paperback with barcode BC-001 on shelf 3 is a *copy* — it has a condition, a location, and a status of loaned or available. Modelling these as one class is the mistake this question exists to catch: you immediately cannot express "we own four copies, three are out", and you cannot put a status on the title without claiming the entire work is on loan. Say the sentence "I want to separate the title from the physical copy" early, and you have essentially answered the question.

**The status enum, then `Book` — the title.** `Book` is pure catalogue data: ISBN, title, author. No status, no barcode, no availability — those belong to copies. It is a `struct` because it is data with no behaviour.

```
enum class ItemStatus { Available, Loaned, Reserved, Lost };
struct Book { string isbn, title, author; };     // the TITLE. No status lives here.
```

**`BookItem` — the physical copy.** Barcode (its identity), the `Book` it is a copy of, and the status. Two copies of the same title hold equal `Book` values but are different objects with different barcodes — which is exactly the distinction you just argued for.

```
class BookItem {
    string barcode;                     // identity: this specific physical object
    Book book;                          // which title it is a copy of
    ItemStatus status = ItemStatus::Available;
public:
    BookItem(string bc, Book b) : barcode(move(bc)), book(move(b)) {}
    const string& getBarcode() const { return barcode; }
    ItemStatus getStatus() const { return status; }
    void setStatus(ItemStatus s) { status = s; }
};
```

**`Member` — and put the limit check on the member.** A member knows what they have borrowed, so the member is who should answer "can I take another one?". Writing `if (member.loans.size() < 5)` inside `Library` would reach through the member into its internals; `m.canBorrow()` asks instead. Same *tell, don't ask* move as `canFit` in the Parking Lot — once you spot the pattern you will place methods correctly by reflex.

`notify()` is the Observer callback. In production it sends an email; here it prints, so the demo can show the notification actually firing.

**`Library` — two maps, and note what each is keyed by.** This is the subtle bit, and it falls straight out of the title/copy split.

```
unordered_map<string, BookItem*> items;            // keyed by BARCODE  — a specific copy
unordered_map<string, vector<Member*>> waitlist;   // keyed by ISBN     — the whole title
```

You reserve a *title*, not a copy: you do not care which of the four copies you get, only that one becomes free. So the waitlist is keyed by ISBN. Lookups of a specific physical object are keyed by barcode. Two maps, two different keys, both correct — and if you had merged Book and BookItem you could not have expressed either.

**Checkpoint.** Every waitlist is a `vector`, not a `set` — reservations are first-come-first-served, so order carries meaning.

**`checkout` — guard clauses, then the two writes.** Two independent reasons to refuse: the member is at their limit, or the copy is not available. Write them as separate early returns rather than one compound condition, so that returning a reason later is a one-line change. Then flip the status and record the loan — both must happen, or the system's two halves disagree.

**`checkin` — where the Observer fires.** Free the copy, clear the member's loan, then look up the waitlist *for that title* and tell the person at the front. Note the last line: the copy goes to `Reserved`, not `Available`.

```
auto it = waitlist.find(isbn);
if (it != waitlist.end() && !it->second.empty()) {
    it->second.front()->notify("Your reserved copy of " + isbn + " is ready");
    it->second.erase(it->second.begin());
    item.setStatus(ItemStatus::Reserved);   // held FOR THEM — not free-for-all
}
```

**That `Reserved` line is worth pointing at deliberately.** Without it you have emailed someone "your book is ready" and simultaneously let the next walk-in take it — a real and very annoying bug. Adding the hold shows you thought past the happy path. The natural follow-up is "how long is it held for?", and the answer is a timestamp on the reservation plus a sweep job that releases expired holds — which is the same expiry mechanism as the Parcel Locker in Q9.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

enum class ItemStatus { Available, Loaned, Reserved, Lost };

struct Book { string isbn, title, author; };   // the catalog title

class BookItem {                               // a physical copy
    string barcode; Book book; ItemStatus status = ItemStatus::Available;
public:
    BookItem(string bc, Book b) : barcode(move(bc)), book(move(b)) {}
    const string& getBarcode() const { return barcode; }
    ItemStatus getStatus() const { return status; }
    void setStatus(ItemStatus s) { status = s; }
};

class Member {
    string id, name;
    vector<string> borrowed;
    int maxBooks = 5;
public:
    Member(string id, string n) : id(move(id)), name(move(n)) {}
    const string& getName() const { return name; }
    bool canBorrow() const { return (int)borrowed.size() < maxBooks; }
    void addLoan(const string& bc) { borrowed.push_back(bc); }
    void returnLoan(const string& bc) {
        borrowed.erase(remove(borrowed.begin(), borrowed.end(), bc), borrowed.end());
    }
    void notify(const string& msg) {           // the Observer callback
        cout << "  [notify " << name << "] " << msg << "\n";
    }
};

class Library {
    unordered_map<string, BookItem*> items;            // barcode -> physical copy
    unordered_map<string, vector<Member*>> waitlist;   // isbn -> members waiting, in order
public:
    void addItem(BookItem* item) { items[item->getBarcode()] = item; }

    void reserve(const string& isbn, Member& m) {      // Observer: subscribe to a TITLE
        waitlist[isbn].push_back(&m);
    }

    bool checkout(Member& m, BookItem& item) {
        if (!m.canBorrow()) return false;                          // hit the loan limit
        if (item.getStatus() != ItemStatus::Available) return false;  // already out
        item.setStatus(ItemStatus::Loaned);
        m.addLoan(item.getBarcode());                  // + due date, + Loan record
        return true;
    }

    void checkin(Member& m, BookItem& item, const string& isbn) {
        item.setStatus(ItemStatus::Available);
        m.returnLoan(item.getBarcode());

        auto it = waitlist.find(isbn);                 // Observer: notify the next in line
        if (it != waitlist.end() && !it->second.empty()) {
            it->second.front()->notify("Your reserved copy of " + isbn + " is ready");
            it->second.erase(it->second.begin());
            item.setStatus(ItemStatus::Reserved);      // held for them, not free-for-all
        }
    }
};
```

##### Run it yourself

Two physical copies of one title, three members, and a reservation that fires on return.

```
int main() {
    Book clrs{ "978-0262033848", "Introduction to Algorithms", "CLRS" };
    BookItem copy1("BC-001", clrs);          // two copies...
    BookItem copy2("BC-002", clrs);          // ...of ONE title

    Member alice("M1", "Alice"), riya("M2", "Riya"), sam("M3", "Sam");

    Library lib;
    lib.addItem(&copy1);
    lib.addItem(&copy2);

    cout << "alice -> copy1 : " << (lib.checkout(alice, copy1) ? "ok" : "denied") << "\n";
    cout << "riya -> copy1 : " << (lib.checkout(riya, copy1) ? "ok" : "denied") << "\n";
    cout << "riya -> copy2 : " << (lib.checkout(riya, copy2) ? "ok" : "denied") << "\n";

    lib.reserve(clrs.isbn, sam);             // both copies out; Sam joins the queue
    cout << "sam reserved the title\n";

    cout << "alice returns copy1:\n";
    lib.checkin(alice, copy1, clrs.isbn);     // <- Observer fires here

    cout << "copy1 status now : "
         << (copy1.getStatus() == ItemStatus::Reserved ? "Reserved" : "Available") << "\n";
    return 0;
}
```

**Output**
`alice -> copy1 : ok`
`riya -> copy1 : denied`  ← same copy, already loaned
`riya -> copy2 : ok`  ← different copy, same title — the whole point
`sam reserved the title`
`alice returns copy1:`
`[notify Sam] Your reserved copy of 978-0262033848 is ready`
`copy1 status now : Reserved`
Lines two and three are the ones that justify the title/copy split — the *same title* was simultaneously denied and granted, because the request is really about a specific physical object. A single merged class cannot produce those two lines.

**Follow-up 1 — "Late fines."** A `FineStrategy` (per-day rate, cap) from due date vs return date.

**Follow-up 2 — "Reservations."** Modeled above: on check-in, notify the first waiting member (Observer).

**Follow-up 3 — "Fast search."** Indexes: `author → [isbn]`, a title trie, ISBN hash map.

MediumCommon variant

## Design a Parcel Locker System

A twin of Parking Lot — same "allocate a slot that fits" shape.

##### Clarify

Package goes into the smallest locker that fits; customer gets a one-time code; pickup within N days else return. Many locker **locations**; handle one at a time. Out of scope: logistics, payments.

##### How to think

**Nouns:** locker, package, location, assignment (code + expiry). Locker size is a fixed set → enum.

**Verbs:** deposit (allocate + code), pickup (validate code + free).

**What varies?** allocation policy (best-fit to save big lockers vs first-fit) → **Strategy**. Same "smaller fits in bigger" rule as Parking Lot.

**Notice the reuse:** this is Parking Lot with "spot"→"locker", "ticket"→"code+expiry". Recognising that in the interview is a strong signal.

##### UML

A location owns its lockers and delegates "which locker fits best?" to an allocation strategy.

##### Build order — what to type, and in what order

By now the ladder should feel routine, and that is the real lesson of this problem: **you have already designed it.** Strip the words away and a parcel locker is a Parking Lot — a pool of fixed slots in several sizes, an allocation policy, something occupying a slot, and a release. Recognising a design you have already done is a genuine interview skill, and it is worth saying out loud: "this is structurally the parking lot; let me reuse that shape."

| Parking Lot | Parcel Locker | Same idea? |
| --- | --- | --- |
| `ParkingSpot` + `SpotType` | `Locker` + `LockerSize` | Yes — a sized slot |
| `canFit(VehicleType)` | `fits(LockerSize)` | Yes — bigger accepts smaller |
| `SpotStrategy` | `AllocationStrategy` | Yes — swappable policy |
| `Ticket` | `Assignment` (code + expiry) | Nearly — plus a **secret** and a **deadline** |

So only the last row is new, and that is where your time should go.

**Enum and package, then `Locker`.** Declare `LockerSize` in ascending order — Small, Medium, Large, XL — because that turns the fit rule into a single integer comparison instead of the three-branch version the Parking Lot needed.

```
enum class LockerSize { Small, Medium, Large, XL };      // ASCENDING — the fit rule needs it

bool fits(LockerSize pkg) const { return (int)size >= (int)pkg; }   // bigger is fine
```

**Compare this to `canFit` in Q6.** The parking lot needed three branches because vehicle types and spot types are different enums that do not line up. Here one enum serves both roles and is ordered, so the rule collapses to `>=`. Choosing your enums so a rule becomes a comparison is a small, very real design skill — and if the interviewer adds a size that breaks the ordering, you fall back to the explicit version.

**The allocation strategy — and pick best-fit, then justify it.** Interface first as always. But which policy? First-fit is one line shorter; best-fit — the *smallest* locker the package fits in — is the right answer and you should say why: first-fit will happily put a paperback in the XL locker, and then the microwave that arrives an hour later has nowhere to go.

```
Locker* allocate(vector<LockerPtr>& lockers, LockerSize s) override {
    Locker* best = nullptr;
    for (auto& l : lockers)
        if (l->isFree() && l->fits(s))
            if (!best || (int)l->getSize() < (int)best->getSize())    // strictly smaller
                best = l.get();
    return best;
}
```

Note `l.get()`: the vector owns the lockers through `unique_ptr`, and the strategy is only borrowing a look at one. Returning a raw `Locker*` is correct here — it says "here is one, I am not transferring ownership". Returning `unique_ptr` would try to steal it out of the vector and would not compile.

**`Assignment` — the two genuinely new fields.** This is the part that is not the parking lot. A ticket you keep in your pocket; a locker code is a **secret** that anyone who learns it can use, and it must **expire** so an uncollected parcel does not occupy a locker forever.

```
struct Assignment {
    string lockerId, code;
    chrono::system_clock::time_point expiry;      // uncollected parcels must not squat
};
```

**Say something about the code being random and short-lived**, because this is where security-mindedness shows. A six-digit code is a million possibilities; that is fine when it lives 72 hours and the locker locks out after a few wrong attempts, and it is *not* fine on its own. The three things to mention: generate it from a proper random source rather than `rand()`, rate-limit attempts, and expire it. Nobody expects you to implement all three — naming them is the point.

**`LockerLocation` — deposit and pickup.** `deposit` returns `optional<Assignment>`, which is the honest signature: sometimes there is no locker, and that is a normal outcome rather than an error. `pickup` has three ways to fail and each deserves its own line.

```
bool pickup(const string& code) {
    auto it = byCode.find(code);
    if (it == byCode.end()) return false;                              // 1. wrong code
    if (chrono::system_clock::now() > it->second.expiry) return false; // 2. too late
    for (auto& l : lockers)
        if (l->getId() == it->second.lockerId) l->free();              // 3. open + release
    byCode.erase(it);                                                  // code is single-use
    return true;
}
```

The `byCode.erase(it)` is the line to point at: without it the code keeps working forever and the locker can be reopened after someone else has used it. Single-use is a property you have to actively implement.

**Checkpoint.** `deposit` returns `nullopt` on failure and never occupies a locker it did not get. `pickup` erases the code on success. The linear scan to find the locker by id is fine at this scale — but say "in production I'd index this" as you write it.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

enum class LockerSize { Small, Medium, Large, XL };
struct Package { string orderId; LockerSize size; };

class Locker {
    string id; LockerSize size; bool occupied = false;
public:
    Locker(string id, LockerSize s) : id(move(id)), size(s) {}
    const string& getId() const { return id; }
    LockerSize getSize()  const { return size; }
    bool isFree()         const { return !occupied; }
    bool fits(LockerSize pkg) const { return (int)size >= (int)pkg; }  // bigger is OK
    void occupy() { occupied = true; }
    void free()   { occupied = false; }
};
using LockerPtr = unique_ptr<Locker>;

struct Assignment { string lockerId, code; chrono::system_clock::time_point expiry; };

// Strategy: best-fit (smallest locker that fits) keeps big lockers free for big packages.
class AllocationStrategy {
public:
    virtual Locker* allocate(vector<LockerPtr>& lockers, LockerSize s) = 0;
    virtual ~AllocationStrategy() = default;
};
class BestFit : public AllocationStrategy {
public:
    Locker* allocate(vector<LockerPtr>& lockers, LockerSize s) override {
        Locker* best = nullptr;
        for (auto& l : lockers)
            if (l->isFree() && l->fits(s))
                if (!best || (int)l->getSize() < (int)best->getSize()) best = l.get();
        return best;
    }
};

class LockerLocation {
    vector<LockerPtr> lockers;
    unique_ptr<AllocationStrategy> strategy = make_unique<BestFit>();
    unordered_map<string, Assignment> byCode;
    string genCode() {
        static mt19937 rng(random_device{}());
        string c; for (int i = 0; i < 6; ++i) c += char('0' + rng() % 10); return c;
    }
public:
    void addLocker(string id, LockerSize s) {
        lockers.push_back(make_unique<Locker>(move(id), s));
    }
    optional<Assignment> deposit(const Package& p) {
        Locker* l = strategy->allocate(lockers, p.size);
        if (!l) return nullopt;                                    // none available
        l->occupy();
        Assignment a{ l->getId(), genCode(),
                      chrono::system_clock::now() + chrono::hours(72) };
        byCode[a.code] = a;
        return a;                                                  // notify customer
    }
    bool pickup(const string& code) {
        auto it = byCode.find(code);
        if (it == byCode.end()) return false;                      // wrong code
        if (chrono::system_clock::now() > it->second.expiry) return false;  // expired
        for (auto& l : lockers) if (l->getId() == it->second.lockerId) l->free();
        byCode.erase(it);
        return true;
    }
};
```

##### Run it yourself

Three lockers in three sizes. Watch best-fit refuse to waste the big one, and watch a code stop working the moment it is used.

```
int main() {
    LockerLocation loc;
    loc.addLocker("L1-Small",  LockerSize::Small);
    loc.addLocker("L2-Medium", LockerSize::Medium);
    loc.addLocker("L3-Large",  LockerSize::Large);

    auto a1 = loc.deposit({ "ORD-1", LockerSize::Small });
    cout << "small parcel  -> " << a1->lockerId << "\n";      // best fit: the Small one

    auto a2 = loc.deposit({ "ORD-2", LockerSize::Small });
    cout << "small parcel  -> " << a2->lockerId << "\n";      // Small taken -> Medium

    auto a3 = loc.deposit({ "ORD-3", LockerSize::Large });
    cout << "large parcel  -> " << a3->lockerId << "\n";      // only the Large fits

    auto a4 = loc.deposit({ "ORD-4", LockerSize::Large });
    cout << "large parcel  -> " << (a4 ? a4->lockerId : "none available") << "\n";

    cout << "correct code  : " << (loc.pickup(a1->code) ? "opened" : "denied") << "\n";
    cout << "same code again: " << (loc.pickup(a1->code) ? "opened" : "denied") << "\n";
    cout << "wrong code    : " << (loc.pickup("000000")  ? "opened" : "denied") << "\n";

    auto a5 = loc.deposit({ "ORD-5", LockerSize::Small });
    cout << "L1 reused     -> " << a5->lockerId << "\n";
    return 0;
}
```

**Output**
`small parcel -> L1-Small`
`small parcel -> L2-Medium`  ← smallest *available* that fits
`large parcel -> L3-Large`
`large parcel -> none available`
`correct code : opened`
`same code again: denied`  ← single-use, thanks to the `erase`
`wrong code : denied`
`L1 reused -> L1-Small`
Line three is the argument for best-fit: had the first parcel taken the Large locker, that third delivery would have been turned away with two lockers standing empty.

**Follow-up 1 — "Uncollected package."** A sweeper scans `byCode` for past-expiry entries, frees the locker, fires a return event (Observer/NotificationService).

**Follow-up 2 — "No fitting locker."** `deposit` returns `nullopt`; try another location or queue. Discuss best-fit vs first-fit tradeoffs.

**Follow-up 3 — "Find nearest location."** Add a `LockerService` over many locations with a geo-index (geohash/kd-tree) — a bridge toward HLD.

Medium

## Design an ATM

State machine for the session + Chain of Responsibility for cash.

##### Clarify

Operations: check balance, withdraw, deposit. Auth = card + PIN. Dispense using available denominations. Abstract the bank behind a `BankService`.

##### How to think

**Nouns:** ATM, card, account, transaction, cash-dispenser. Session stages are modes → **State**.

**Verbs:** insert card, enter PIN, select txn, withdraw. You can't withdraw before auth → the State pattern enforces legal order.

**Second insight:** breaking an amount into notes = "try biggest note, pass the remainder down" → **Chain of Responsibility**, which reads cleaner than nested loops.

##### State diagram

```
Idle → CardInserted → Authenticated → SelectTxn → Dispensing → Idle
                 (wrong PIN ×3 → block card → Idle)
```

Each stage is a State subclass. Cash breakdown uses a chain: 2000 → 500 → 100.

##### Build order — what to type, and in what order

Two patterns in one design, and they cover completely separate concerns — which is exactly why the question is asked. **State** drives the session (card in, PIN entered, transaction chosen); **Chain of Responsibility** drives the cash dispensing. Build them in that order, because the state machine is the skeleton and the chain hangs off one transition.

**The session states first — same shape as the Vending Machine.** Idle → CardInserted → PinEntered → SelectingTransaction → Dispensing → Idle. If you did Q5 this is muscle memory: a `State` interface with one method per event, an `ATM` that forwards every event to its current state and contains no mode conditionals, and out-of-line transition bodies written after all state classes exist.

**Say the reuse aloud.** "This is the same state-machine skeleton as the vending machine, so let me sketch it quickly and spend the time on the cash dispensing, which is the interesting part." Interviewers value the triage. Writing out all six state classes in full is a way to spend twenty minutes proving something you already proved in the first five.

**Now the chain — and understand why it is a chain at all.** The problem: dispense ₹2600 from notes of 2000, 500 and 100. The obvious solution is a loop over a sorted denomination array, and honestly that works. The reason to reach for Chain of Responsibility instead is that each denomination becomes an **independently configurable link**: this ATM has no 2000s loaded, that one has a 200 cassette, a third refuses to give more than ten 100s. With a chain you rewire the links; with a loop you edit the loop.

```
class CashDispenser {
protected:
    int note, count;                    // this link's denomination and how many are left
    CashDispenser* next = nullptr;      // the next-smaller denomination
public:
    void setNext(CashDispenser* n) { next = n; }
    ...
};
```

Order the chain **highest denomination first**. Each link gives out as many of its own note as it can, then hands the remainder down. That greedy pass is what makes the cash count come out minimal.

**The bug you must avoid — and it is the whole question.** Here is the natural first attempt, and it is wrong:

```
bool dispense(int amount) {                 // BROKEN — do not write this
    int give = min(amount / note, count);
    count -= give;                          // <-- money already gone from the cassette
    int remaining = amount - give * note;
    if (remaining == 0) return true;
    if (next) return next->dispense(remaining);
    return false;                           // ...but we return false having ALREADY deducted
}
```

Trace it: ask for ₹250 from an ATM holding only 100s. The 100-link hands out two notes, deducts them, has ₹50 left over, finds no next link, and returns `false`. The withdrawal is declined — and the machine's records now say two hundred-rupee notes went out. Every declined transaction silently destroys cash.

**The fix is two phases: ask, then act.** `canDispense()` walks the whole chain and mutates nothing; only if it returns true do you call `dispense()`, which is then guaranteed to succeed. This is exactly the "validate before you commit" discipline behind database transactions, and naming that parallel is a strong move.

```
bool canDispense(int amount) const {        // PHASE 1: pure query, touches nothing
    if (amount == 0) return true;
    int give      = min(amount / note, count);
    int remaining = amount - give * note;
    if (remaining == 0) return true;
    return next ? next->canDispense(remaining) : false;
}

// caller:
if (d2000.canDispense(amt)) d2000.dispense(amt);      // PHASE 2: now it cannot fail
else                        cout << "declined\n";
```

**Checkpoint.** `canDispense` is `const` and assigns to nothing. `dispense` is only ever reached after it returned true. Both recurse into `next` and both handle `next == nullptr`.

**Wire the chain, then connect it to the state machine.** The links are built once at startup; `DispensingState` just calls the head of the chain. That is the only point where the two patterns touch — and keeping that seam small is the reason the design is worth two patterns instead of one big class.

**The follow-up that separates good from great:** "does greedy always give the right answer?" No. Greedy is optimal for *canonical* currency systems, which every real currency is. Invent denominations of 1, 3 and 4 and ask for 6: greedy takes a 4 and then cannot make 2, while 3 + 3 works fine. The general problem is coin change and needs dynamic programming — which you have already solved in the DSA sheet. Saying "greedy is safe here because rupee denominations are canonical, but in general this is the coin-change DP" ties your two rounds together and is exactly the kind of answer that gets remembered.

##### Clean C++ (the cash-dispensing chain — the interesting part)

```
#include <bits/stdc++.h>
using namespace std;

class CashDispenser {                       // one link per denomination
protected:
    int note, count;
    CashDispenser* next = nullptr;
public:
    CashDispenser(int note, int count) : note(note), count(count) {}
    void setNext(CashDispenser* n) { next = n; }

    // PHASE 1 — can the chain make this amount at all? Changes nothing.
    bool canDispense(int amount) const {
        if (amount == 0) return true;
        int give      = min(amount / note, count);
        int remaining = amount - give * note;
        if (remaining == 0) return true;
        return next ? next->canDispense(remaining) : false;
    }

    // PHASE 2 — hand out the notes. Only ever called after canDispense() returned true.
    void dispense(int amount) {
        if (amount == 0) return;
        int give = min(amount / note, count);
        if (give > 0) {
            count -= give;
            cout << "  " << give << " x " << note << "\n";
        }
        int remaining = amount - give * note;
        if (remaining > 0 && next) next->dispense(remaining);
    }
};
// Build the chain highest-denomination first:
//   d2000.setNext(&d500);  d500.setNext(&d100);
//   if (d2000.canDispense(2600)) d2000.dispense(2600);
```

##### Run it yourself

Watch the declined withdrawal leave the cassettes untouched — that is the whole point of phase one.

```
int main() {
    CashDispenser d2000(2000, 2), d500(500, 3), d100(100, 5);   // 4000 + 1500 + 500
    d2000.setNext(&d500);
    d500.setNext(&d100);

    auto withdraw = [&](int amt) {
        cout << "withdraw " << amt << ": ";
        if (!d2000.canDispense(amt)) { cout << "DECLINED\n"; return; }
        cout << "\n";
        d2000.dispense(amt);
    };

    withdraw(2600);     // 1x2000 + 1x500 + 1x100
    withdraw(50);       // no note smaller than 100 -> declined, nothing deducted
    withdraw(2100);     // 1x2000 + 1x100
    withdraw(10000);    // more than the machine holds -> declined
    withdraw(600);      // still works: the declines took nothing
    return 0;
}
```

**Output**
`withdraw 2600:`
`1 x 2000`
`1 x 500`
`1 x 100`
`withdraw 50: DECLINED`
`withdraw 2100:`
`1 x 2000`
`1 x 100`
`withdraw 10000: DECLINED`
`withdraw 600:`
`1 x 500`
`1 x 100`
The last line is the proof. After two declines the machine still has exactly the notes it should, and a legitimate ₹600 goes through. With the single-phase version those two declines would have quietly eaten four hundred-rupee notes and this withdrawal would have failed.

**Two patterns, one problem:** **State** governs the session (no withdraw before auth); **Chain of Responsibility** handles denominations without nested loops. Naming both scores well.

**Follow-up 1 — "Not enough notes."** Validate the full breakdown before committing so there's no partial dispense; roll back the debit if it fails.

**Follow-up 2 — "Wrong PIN 3×."** Track attempts in the auth state; block the card and move to a terminal state.

**Follow-up 3 — "Atomicity of debit + dispense."** Treat it as a transaction: reserve cash → debit → dispense → confirm; compensate on any failure.

Medium

## Design a Rate Limiter

Strategy showcase; know Token Bucket cold.

##### How to think

**Nouns:** rate limiter, user/key, bucket/window. **Verb:** `allow(user)` → bool.

**What varies?** the algorithm (Fixed Window / Sliding Window / Token Bucket / Leaky Bucket) → put each behind a `RateLimiter` interface (Strategy). Implement Token Bucket — the common default (allows small bursts, smooth refill).

##### Build order — what to type, and in what order

Small in code, dense in reasoning. The design is one interface and one class; almost all the value is in *which* algorithm you pick and whether you can defend it. Spend your minutes accordingly.

**The interface first, and make it per-key.** `allow(userId)` returning a bool. Two decisions hide in that one signature. It takes a key — because limits are per-user, per-IP or per-API-key, never global. And it returns a plain bool rather than throwing, because being rate-limited is the expected steady state of a busy API, not an exception.

```
class RateLimiter {
public:
    virtual ~RateLimiter() = default;
    virtual bool allow(const string& userId) = 0;
};
```

Everything else is a strategy behind this: token bucket, leaky bucket, fixed window, sliding window log, sliding window counter. Say that you know the list, then pick one and justify it.

**Choose token bucket, and say why in one sentence.** The comparison is worth having ready, because "which algorithm and why" is the entire question.

| Algorithm | Allows bursts? | Memory per user | Problem |
| --- | --- | --- | --- |
| Fixed window | Yes, accidentally | 1 counter | 2× the limit across a window boundary |
| Sliding window log | Exactly correct | 1 timestamp *per request* | Memory blows up under load |
| Leaky bucket | No — smooths output | queue | Adds latency; bursts get delayed not dropped |
| **Token bucket** | **Yes, deliberately** | **2 numbers** | Two parameters to tune |

**The sentence:** "I'll use a token bucket — it's O(1) time and two numbers of memory per user, and unlike a fixed window it deliberately allows a controlled burst, which matches how real clients behave: quiet, then a spike, then quiet again." The fixed-window flaw is the detail worth spelling out: with a limit of 100 per minute, a client can send 100 at 11:59:59 and 100 more at 12:00:00 — 200 requests in one second, entirely within the rules.

**The bucket state — and the trick that makes it O(1).** Two fields per user: how many tokens are left, and when we last looked. That is all.

```
struct Bucket {
    double tokens;                          // double, not int — allows fractional refill
    chrono::steady_clock::time_point last;  // when we last touched this bucket
};
```

**There is no background thread refilling buckets, and that is the elegant part.** A timer topping up millions of buckets every tick would be enormously wasteful when most users are idle. Instead you refill **lazily**: when a request arrives, compute how long it has been since you last looked and add that many tokens right then. A user who has not called for an hour costs zero CPU during that hour. Explaining lazy refill is the single best thing you can say on this question.

`tokens` is a `double` because 200 milliseconds at 5 tokens per second is exactly one token, but at 3 per second it is 0.6 — and truncating that to zero every time would slowly starve users of their allowance.

**`allow()` — four lines, in this exact order.** Lock, refill, then spend. Refilling before checking is essential: check first and you reject a user whose tokens have been sitting there regenerating for the last ten seconds.

```
bool allow(const string& user) override {
    lock_guard<mutex> lock(m);
    auto now = chrono::steady_clock::now();
    auto& b = buckets.try_emplace(user, Bucket{(double)capacity, now}).first->second;

    double elapsed = chrono::duration<double>(now - b.last).count();
    b.tokens = min((double)capacity, b.tokens + elapsed * refillPerSec);   // REFILL first
    b.last   = now;

    if (b.tokens >= 1.0) { b.tokens -= 1.0; return true; }   // spend
    return false;                                            // -> HTTP 429
}
```

Three details to narrate. `try_emplace` creates a full bucket for a first-time user in one lookup instead of a find-then-insert pair. The `min(capacity, ...)` is the cap — without it a user idle for a week accumulates a week of tokens and can flood you the moment they return. And `steady_clock`, not `system_clock`, because a wall-clock adjustment must not hand out free tokens or freeze a user out.

**Checkpoint.** The lock covers the whole read-modify-write. Refill happens before the check. The cap is applied. `last` is updated on every call, including rejected ones.

**Know the two follow-ups before they arrive.** *"Make it work across ten servers."* The map moves to Redis and the read-modify-write must become atomic — a small Lua script, or `INCR` with an expiry for the simpler window algorithms — because ten servers each allowing 100 means 1000. *"That mutex is a bottleneck."* Shard it: an array of mutexes indexed by `hash(user) % 16`, so unrelated users never contend. Both are two-sentence answers and both come up constantly.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

class RateLimiter {                          // Strategy interface
public:
    virtual bool allow(const string& userId) = 0;
    virtual ~RateLimiter() = default;
};

class TokenBucket : public RateLimiter {
    struct Bucket { double tokens; chrono::steady_clock::time_point last; };
    int capacity; double refillPerSec;
    unordered_map<string, Bucket> buckets;
    mutex m;
public:
    TokenBucket(int cap, double ratePerSec) : capacity(cap), refillPerSec(ratePerSec) {}
    bool allow(const string& user) override {
        lock_guard<mutex> lock(m);
        auto now = chrono::steady_clock::now();
        auto& b = buckets.try_emplace(user, Bucket{(double)capacity, now}).first->second;
        double elapsed = chrono::duration<double>(now - b.last).count();
        b.tokens = min((double)capacity, b.tokens + elapsed * refillPerSec);  // refill
        b.last   = now;
        if (b.tokens >= 1.0) { b.tokens -= 1.0; return true; }  // spend a token
        return false;                                          // rejected -> HTTP 429
    }
};
```

##### Run it yourself

A bucket of 3 refilling at 2 tokens per second. Burn the burst, wait, watch it come back.

```
int main() {
    TokenBucket limiter(3, 2.0);          // capacity 3, refills 2 tokens/second

    for (int i = 1; i <= 5; ++i)          // burst of 5 against a bucket of 3
        cout << "req " << i << ": " << (limiter.allow("alice") ? "allowed" : "429") << "\n";

    cout << "-- sleeping 1.1s (~2.2 tokens regenerate) --\n";
    this_thread::sleep_for(chrono::milliseconds(1100));

    for (int i = 6; i <= 8; ++i)
        cout << "req " << i << ": " << (limiter.allow("alice") ? "allowed" : "429") << "\n";

    cout << "different user: "            // separate bucket, starts full
         << (limiter.allow("someone-else") ? "allowed" : "429") << "\n";
    return 0;
}
```

**Output**
`req 1: allowed`  `req 2: allowed`  `req 3: allowed`
`req 4: 429`  `req 5: 429`  ← burst exhausted
`-- sleeping 1.1s (~2.2 tokens regenerate) --`
`req 6: allowed`  `req 7: allowed`  ← 2.2 tokens back, 2 spendable
`req 8: 429`  ← only 0.2 left
`different user: allowed`
Requests 6 and 7 are the demonstration: nothing ran during that sleep, no timer fired, no thread woke up. The tokens were computed from elapsed time at the moment request 6 arrived. And the fractional remainder is why request 8 is refused rather than rounded up into an extra free call.

| Algorithm | Idea | Trade-off |
| --- | --- | --- |
| Fixed window | count per interval | simple; bursty at edges |
| Sliding window | timestamps in a window | accurate; more memory |
| Token bucket | tokens refill at a rate | great default; allows bursts |
| Leaky bucket | queue drains at constant rate | smooths output |

**Follow-up 1 — "Distributed."** Store bucket state in Redis with atomic Lua / `INCR`+`EXPIRE`; every node consults Redis.

**Follow-up 2 — "Different limits per tier."** Config map tier→(capacity,rate); still one Strategy.

MediumClassic

## Design an Elevator System

Tests modeling a moving machine + a scheduling decision.

##### Clarify

N floors, M elevators. Two request kinds: **hall** (outside: floor + up/down) and **cabin** (inside: destination). Goal: pick an elevator + serve efficiently (LOOK). Out of scope: physics, weight, emergencies.

##### How to think

**Nouns:** elevator, request, building/controller. Direction & door-state are fixed sets → enums.

**Verbs:** request (hall/cabin), move/step, pick an elevator.

**has-a:** the controller **owns** M elevators (◆). Each elevator holds its pending target floors.

**What varies?** (a) **which elevator** answers a hall call → **Strategy** (nearest today, SCAN/ML later). (b) an elevator's behaviour depends on its **direction** → that's a State (we model it as a `Direction` field driving `step()`).

##### UML

The system owns M elevators and delegates "which elevator answers?" to a strategy; NearestElevator implements it.

##### UML → code

|  |  |  |
| --- | --- | --- |
| ◆── Elevator (owns M) | → | `vector<unique_ptr<Elevator>> elevators;` |
| up/down target floors | → | `set<int>` (kept sorted so we serve in order) |
| holds a strategy | → | `unique_ptr<SchedulingStrategy> strategy;` |

##### Build order — what to type, and in what order

The first design where the hard part is an **algorithm** rather than a class arrangement. The structure is familiar — entities, a strategy, a service — but the scheduling logic inside is where the interview actually happens, so the build order deliberately front-loads it.

**Separate the two questions before you draw anything.** There are two completely independent decisions in an elevator system, and people who conflate them get lost. **(1) Which lift answers this call?** That is scheduling, it happens once per hall call, and it belongs to the system. **(2) Where does a lift go next?** That is the movement algorithm, it happens on every tick, and it belongs to the lift. Two questions, two homes. Say this out loud and you have already structured the answer.

**The direction enum, then `Elevator`'s *state* — and choose the containers deliberately.** A lift knows its floor, its direction, and its pending targets. The targets are the interesting choice: two **sorted sets**, one for floors above and one for below.

```
enum class Direction { Up, Down, Idle };

int current = 0;
Direction dir = Direction::Idle;
set<int> up;      // targets above me — I want the SMALLEST next
set<int> down;    // targets below me — I want the LARGEST next
```

Why two sets rather than one list of requests? Because the movement rule is "keep going the way you are pointed, serving floors in order, until nothing is left that way". A sorted set gives you the next floor in the current direction in O(log n) — `*up.begin()` going up, `*prev(down.end())` going down — and it deduplicates two people pressing the same button for free. A queue would serve requests in arrival order, which is how you build a lift that goes 1 → 9 → 2 → 8 and gets everyone late.

**This is a DSA choice in an LLD round and you should flag it as one.** "I'll keep targets in two ordered sets so the next stop in the current direction is O(log n) and duplicate presses collapse." That sentence uses the 600 problems you have already done, in the round where people usually forget they have them.

**`step()` — the LOOK algorithm, which is the answer they want.** Serve every target in the direction you are travelling; when there are none left that way, flip. Do not reverse just because someone called from behind you — that is what starves the people already inside.

```
void step() {
    if (dir == Direction::Up && !up.empty()) {
        current = *up.begin(); up.erase(up.begin());          // nearest floor above
        if (up.empty()) dir = down.empty() ? Direction::Idle : Direction::Down;
    } else if (dir == Direction::Down && !down.empty()) {
        auto it = prev(down.end());                           // nearest floor below
        current = *it; down.erase(it);
        if (down.empty()) dir = up.empty() ? Direction::Idle : Direction::Up;
    }
}
```

Name it: this is **LOOK**, the same family as the SCAN / elevator disk-scheduling algorithms. The reason it beats "nearest request first" is **starvation**: nearest-first will bounce a lift between floors 4 and 6 forever while somebody on floor 20 waits all afternoon. Sweeping in one direction bounds everyone's wait. That trade-off — average wait versus worst-case wait — is precisely what the interviewer wants to hear you weigh.

**Checkpoint.** Both branches erase what they just served. Both flip direction only when their own set empties. Both fall through to `Idle` when nothing is pending. A lift with an empty set never moves.

**The scheduling strategy — interface, then a cost function.** "Which lift?" is a policy, so it is a strategy. The implementation is a cost function, and the cost function is where you show judgement.

```
int cost = abs(e->getFloor() - floor) + e->load();     // distance + how busy it already is
```

**Defend the second term.** Distance alone sends every call to the physically nearest lift, which piles all the work onto one car while another sits idle two floors away. Adding the queue length spreads the load. And be honest about what this simple version ignores: a lift travelling *away* from you is scored the same as one travelling *towards* you. Saying "a better cost would penalise a lift moving away, and the ideal is estimated time-to-arrival rather than floor distance" shows you know the model is a simplification — which is much stronger than presenting it as finished.

**`ElevatorSystem` — and note the two different buttons.** This trips people up: a hall call and a cabin call are not the same event. The button in the lobby says "someone at floor 7 wants to go down" and the *system* decides which car answers. The button inside says "this car, take me to 12" and there is nothing to decide.

```
int requestHall(int floor, Direction dir) {      // OUTSIDE button -> scheduler picks
    if (Elevator* e = strategy->pick(elevators, floor, dir)) {
        e->addTarget(floor);
        return e->getId();
    }
    return -1;
}
void requestCabin(int elevatorId, int dest) {    // INSIDE button -> no choice to make
    for (auto& e : elevators) if (e->getId() == elevatorId) e->addTarget(dest);
}
```

Getting these as two distinct methods is a small thing that reads as real understanding of the domain. Interviewers who have asked this question fifty times notice immediately when a candidate models only one button.

**Checkpoint.** Nothing in `ElevatorSystem` knows how a lift decides where to go next; nothing in `Elevator` knows other lifts exist. If either is false, the two questions have leaked into each other.

**Under time pressure, cut the scheduler, not `step()`.** A single-lift system with correct LOOK movement is a much better answer than a four-lift system whose lifts move incoherently. If the clock is going, write one `Elevator` properly and say "the multi-lift case adds a scheduling strategy over the top — here's the cost function I'd use".

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

enum class Direction { Up, Down, Idle };

class Elevator {
    int id, current = 0;
    Direction dir = Direction::Idle;
    set<int> up;      // targets above current, ascending
    set<int> down;    // targets below current, descending when served
public:
    Elevator(int id) : id(id) {}
    int getId()    const { return id; }
    int getFloor() const { return current; }
    int load()     const { return (int)(up.size() + down.size()); }

    void addTarget(int floor) {
        if (floor > current) up.insert(floor);
        else if (floor < current) down.insert(floor);
        if (dir == Direction::Idle)
            dir = up.count(floor) ? Direction::Up : Direction::Down;
    }
    // One tick of the LOOK algorithm: keep going one way until out of targets, then flip.
    void step() {
        if (dir == Direction::Up && !up.empty()) {
            current = *up.begin(); up.erase(up.begin());
            if (up.empty()) dir = down.empty() ? Direction::Idle : Direction::Down;
        } else if (dir == Direction::Down && !down.empty()) {
            auto it = prev(down.end());
            current = *it; down.erase(it);
            if (down.empty()) dir = up.empty() ? Direction::Idle : Direction::Up;
        }
    }
};

// Strategy: which elevator should answer a hall call?
class SchedulingStrategy {
public:
    virtual Elevator* pick(vector<unique_ptr<Elevator>>& els, int floor, Direction dir) = 0;
    virtual ~SchedulingStrategy() = default;
};
class NearestElevator : public SchedulingStrategy {
public:
    Elevator* pick(vector<unique_ptr<Elevator>>& els, int floor, Direction) override {
        Elevator* best = nullptr; int bestCost = INT_MAX;
        for (auto& e : els) {
            int cost = abs(e->getFloor() - floor) + e->load();  // distance + how busy
            if (cost < bestCost) { bestCost = cost; best = e.get(); }
        }
        return best;
    }
};

class ElevatorSystem {
    vector<unique_ptr<Elevator>> elevators;
    unique_ptr<SchedulingStrategy> strategy;
    ElevatorSystem() : strategy(make_unique<NearestElevator>()) {}
public:
    static ElevatorSystem& instance() { static ElevatorSystem s; return s; }
    void addElevator(int id) { elevators.push_back(make_unique<Elevator>(id)); }

    int requestHall(int floor, Direction dir) {           // outside button
        if (Elevator* e = strategy->pick(elevators, floor, dir)) {
            e->addTarget(floor);
            return e->getId();                            // which lift is coming
        }
        return -1;
    }
    void requestCabin(int elevatorId, int dest) {         // inside button
        for (auto& e : elevators) if (e->getId() == elevatorId) e->addTarget(dest);
    }
    void tick() { for (auto& e : elevators) e->step(); }  // advance the simulation

    string status() const {                               // for the driver / for debugging
        string out;
        for (const auto& e : elevators)
            out += "  lift " + to_string(e->getId()) + " @ floor "
                 + to_string(e->getFloor()) + "\n";
        return out;
    }
};
```

##### Run it yourself

Two lifts, a few calls, and a tick-based simulation so you can watch LOOK sweep.

```
int main() {
    auto& sys = ElevatorSystem::instance();
    sys.addElevator(1);
    sys.addElevator(2);
    cout << "start:\n" << sys.status();

    cout << "hall call: floor 5, going up   -> lift "
         << sys.requestHall(5, Direction::Up) << "\n";
    cout << "hall call: floor 3, going down -> lift "
         << sys.requestHall(3, Direction::Down) << "\n";

    sys.tick();
    cout << "after tick 1:\n" << sys.status();

    sys.requestCabin(1, 2);                  // rider inside lift 1 presses floor 2
    cout << "lift 1 rider presses 2\n";

    sys.tick();
    cout << "after tick 2:\n" << sys.status();
    return 0;
}
```

**Output**
`start:`
`lift 1 @ floor 0`  `lift 2 @ floor 0`
`hall call: floor 5, going up -> lift 1`
`hall call: floor 3, going down -> lift 2`  ← lift 1 already has work, so cost sent it to 2
`after tick 1:`
`lift 1 @ floor 5`  `lift 2 @ floor 3`
`lift 1 rider presses 2`
`after tick 2:`
`lift 1 @ floor 2`  `lift 2 @ floor 3`
The second hall call is the line worth pointing at. Both lifts were sitting on floor 0, equally far from floor 3 — the load term in the cost function is the only reason the call went to the free lift instead of piling onto lift 1.

**Follow-up 1 — "Better scheduling."** Swap in a SCAN/LOOK strategy that prefers same-direction hall calls; the `step()` already approximates LOOK. Only the Strategy class changes.

**Follow-up 2 — "Make it real-time / concurrent."** Give each elevator its own thread + a thread-safe request queue; the controller pushes hall calls; guard shared state with a mutex/condition variable.

**Follow-up 3 — "Express elevators / restricted floors."** Add an allowed-floor set per elevator; the Strategy filters candidates. Pure extension.

Medium

## Design a Notification Service

A pattern sampler: Observer + Strategy + Factory (+ Decorator).

##### How to think

**Nouns:** notification, channel (email/SMS/push), user, topic/subscription.

**What varies?** the *channel* → **Strategy** behind a `Channel` interface, created by a **Factory**. "Users subscribe to topics and get notified" → **Observer**. Cross-cutting extras (retry/log) → **Decorator**.

##### UML

Observer (service→subscribers) + Strategy (Channel) + Factory (creates the right channel).

##### Build order — what to type, and in what order

Three patterns in one design, and the reason this problem is worth doing is that they are **not interchangeable** — each solves a different question. Before typing, be able to say which is which in one line each:

| Pattern | The question it answers | Lives in |
| --- | --- | --- |
| **Observer** | *Who* should hear about this event? | `NotificationService` + `Subscriber` |
| **Strategy** | *How* is a message physically delivered? | `Channel` + its three implementations |
| **Factory** | *Which* concrete channel object do I build for this enum? | `ChannelFactory` |

**If you can say those three sentences you have passed the question**, because the failure mode here is not bad code — it is naming three patterns and then wiring them into a design where two of them do nothing. Watch specifically for the seam: something has to actually *call* the factory, and if nothing does, the factory is decoration.

**`Channel` and its implementations — the Strategy.** The interface is one method: send a string to a recipient. Email, SMS and push differ enormously in their real implementations — SMTP, a carrier API, APNs tokens — and that is precisely why the caller must not know which one it holds.

```
class Channel {
public:
    virtual ~Channel() = default;
    virtual void send(const string& to, const string& msg) = 0;
};
```

Keep the signature this narrow. The temptation is to add a subject line for email, a sender id for SMS, a badge count for push — and now the interface is the union of three APIs and no longer abstracts anything. If channels genuinely need different data, the answer is a small `Message` struct passed to all of them, not extra parameters.

**`ChannelFactory` — and be clear about what it buys.** The factory turns a `ChannelType` value into a `Channel` object. Its real value is that it is the **only place in the codebase that names the concrete classes**. Adding WhatsApp means one new class and one new `case`; nothing else in the system changes.

```
static unique_ptr<Channel> create(ChannelType t) {
    switch (t) {
        case ChannelType::Email: return make_unique<EmailChannel>();
        case ChannelType::Sms:   return make_unique<SmsChannel>();
        default:                 return make_unique<PushChannel>();
    }
}
```

**Expect the challenge "isn't that switch exactly the coupling you claimed to remove?"** It is a fair question and the answer is: the switch does not disappear, it gets **localised**. Without a factory that same switch appears at every call site; with one it appears once. If the interviewer pushes further, the registry version — a map from enum to a creator lambda, populated at startup — removes even that, at the cost of construction being harder to follow. Knowing both, and knowing why you would usually still write the switch, is the complete answer.

**`Subscriber`, then `User` — this is the seam.** `Subscriber` is the Observer interface: one callback. `User` is the concrete observer, and it is where all three patterns finally meet — it receives the event, and for each channel it prefers, asks the factory to build one and tells it to send.

```
void onNotify(const string& msg) override {
    for (ChannelType t : prefs)
        ChannelFactory::create(t)->send(name, msg);   // Observer -> Factory -> Strategy
}
```

That single line is the whole design working. Point at it explicitly: "the service fans out to subscribers, each subscriber decides its own channels, and the factory builds them." Without a class like `User`, the channels and the factory are unreachable code — which is the most common way this answer quietly fails.

**`NotificationService` — and one line that matters more than it looks.** Topic to subscribers, subscribe appends, publish iterates. The detail worth getting right:

```
auto it = topics.find(topic);        // NOT topics[topic]
if (it == topics.end()) return;
for (auto* s : it->second) s->onNotify(msg);
```

**`operator[]` on a map *inserts* when the key is missing.** Publishing to a topic nobody subscribes to would silently create an empty vector for it — so a typo in a topic name, or a publisher emitting per-order topics, grows the map without bound. It is a real memory leak that never looks like one. Using `find` in a read path is a small habit that interviewers notice, and it is worth calling out as you type.

**Checkpoint.** The service never mentions `Channel`, `ChannelType` or the factory — it only knows `Subscriber`. If it knows about channels, the Observer and Strategy layers have collapsed into each other.

**Know the two things a real system adds.** Nobody expects them coded, but naming them lands well. **Retries:** channels fail, so delivery goes onto a queue with exponential backoff rather than being attempted inline — note that `publish` currently blocks the caller until every email is sent. **Deduplication and preferences:** an idempotency key so a retried publish does not double-notify, plus quiet hours and per-topic opt-outs. Both are one sentence each and both are what the follow-ups will be.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

class Channel {                              // Strategy: one per delivery mechanism
public:
    virtual ~Channel() = default;
    virtual void send(const string& to, const string& msg) = 0;
};
class EmailChannel : public Channel {
public: void send(const string& to, const string& m) override { cout << "  email -> " << to << " : " << m << "\n"; }
};
class SmsChannel : public Channel {
public: void send(const string& to, const string& m) override { cout << "  sms   -> " << to << " : " << m << "\n"; }
};
class PushChannel : public Channel {
public: void send(const string& to, const string& m) override { cout << "  push  -> " << to << " : " << m << "\n"; }
};

enum class ChannelType { Email, Sms, Push };

class ChannelFactory {                       // Factory: the ONE place that names concrete types
public:
    static unique_ptr<Channel> create(ChannelType t) {
        switch (t) {
            case ChannelType::Email: return make_unique<EmailChannel>();
            case ChannelType::Sms:   return make_unique<SmsChannel>();
            default:                 return make_unique<PushChannel>();
        }
    }
};

class Subscriber {                           // Observer
public:
    virtual ~Subscriber() = default;
    virtual void onNotify(const string& msg) = 0;
};

class User : public Subscriber {             // where all three patterns meet
    string name;
    vector<ChannelType> prefs;               // this user wants email + push, that one only sms
public:
    User(string n, vector<ChannelType> p) : name(move(n)), prefs(move(p)) {}
    void onNotify(const string& msg) override {
        for (ChannelType t : prefs)
            ChannelFactory::create(t)->send(name, msg);   // Factory builds it, Strategy sends it
    }
};

class NotificationService {                  // Subject: knows subscribers, not channels
    unordered_map<string, vector<Subscriber*>> topics;    // topic -> subscribers
public:
    void subscribe(const string& topic, Subscriber* s) { topics[topic].push_back(s); }

    void publish(const string& topic, const string& msg) {
        auto it = topics.find(topic);        // find, NOT topics[topic] — see the note below
        if (it == topics.end()) return;      // nobody listening is normal, not an error
        for (auto* s : it->second) s->onNotify(msg);      // fan out
    }
};
```

##### Run it yourself

Three users with different channel preferences, two topics, and one publish to a topic nobody is listening to.

```
int main() {
    NotificationService svc;

    User alice("alice", { ChannelType::Email, ChannelType::Push });   // two channels
    User riya("riya",     { ChannelType::Sms });
    User sam ("sam",      { ChannelType::Email });

    svc.subscribe("order.shipped", &alice);
    svc.subscribe("order.shipped", &riya);
    svc.subscribe("price.drop",    &sam);

    cout << "publish -> order.shipped\n";
    svc.publish("order.shipped", "Your order has shipped");

    cout << "publish -> price.drop\n";
    svc.publish("price.drop", "Kindle is 20% off");

    cout << "publish -> nobody.listening\n";
    svc.publish("nobody.listening", "hello?");        // no subscribers, no crash, no insert
    return 0;
}
```

**Output**
`publish -> order.shipped`
`email -> alice : Your order has shipped`
`push -> alice : Your order has shipped`
`sms -> riya : Your order has shipped`
`publish -> price.drop`
`email -> sam : Kindle is 20% off`
`publish -> nobody.listening`
One `publish` call produced three deliveries across three different transports, and `NotificationService` does not contain the word "email" anywhere. That is what the three patterns bought, and it is the demonstration to hand the interviewer.

**Where Decorator fits:** wrap a channel to add logging / retry / rate-limiting per send without editing the channel classes.

**Follow-up 1 — "Respect user channel prefs."** A `UserPreference` map selects which channels via the Factory.

**Follow-up 2 — "Guaranteed delivery."** Queue + retry with backoff; dead-letter after N failures.

**Follow-up 3 — "Millions of notifications."** Async workers consuming a message queue (bridges to HLD).

Hard

## Design Movie Ticket Booking (BookMyShow)

The concurrency question: how do you stop two users booking the same seat?

##### Clarify

City → cinema → screen → show; each show has a seat map. **Core challenge:** concurrent booking of the same seat must be prevented. Seat is *held* with a timeout, then payment confirms.

##### How to think

**Nouns:** Movie, Cinema, Screen, Show, Seat, ShowSeat (per-show status), Booking, Payment.

**The one that matters:** seat availability is *per show*, so model a `ShowSeat` (status per show), not just a physical `Seat`.

**What varies?** payment method → Strategy. Booking lifecycle → State (Created→Held→Paid→Confirmed/Cancelled).

**Concurrency insight:** make each seat's state transition **atomic** (lock or compare-and-set). Book all requested seats all-or-nothing; a short hold with expiry prevents seats being locked forever if payment stalls.

##### UML

A Show owns its per-show seats; the BookingService briefly uses seats (hold→confirm) and a PaymentStrategy.

##### Build order — what to type, and in what order

The first genuinely hard problem, and the difficulty is not the class diagram — it is that **two people can click the same seat at the same millisecond**. Everything below exists to make that impossible.

**State the race before you design anything.** "The dangerous operation is check-then-act: read that seat A1 is available, then mark it taken. Two threads can both pass the check before either writes, and both users get seat A1. So availability-check and claim have to be a single atomic step." Say that sentence first. Everything you write afterwards is visibly a response to a problem you identified, rather than defensive code the interviewer had to ask for.

**Three statuses, not two — and the middle one is the design.** Available and Booked are obvious. **Held** is the one that makes online ticketing work: the seat is yours for five minutes while you enter your card details, and it returns to the pool if you wander off.

```
enum class SeatStatus { Available, Held, Booked };
```

Without `Held` you must choose between two broken options: mark the seat Booked before payment succeeds — and lose the seat forever when the card is declined — or leave it Available during payment, and sell it twice. The three-state model is the answer to both, and it is why every real booking system has a hold.

**Put the lock on the `ShowSeat`, and understand why not on the service.** Each seat carries its own mutex. The lazy alternative — one big lock inside `BookingService` — is correct but serialises the entire cinema: two people booking different films in different screens wait for each other.

```
class ShowSeat {
    string id;
    SeatStatus status = SeatStatus::Available;
    string heldBy;
    chrono::steady_clock::time_point holdExpiry;
    mutex m;                                 // ONE LOCK PER SEAT — maximum concurrency
public:
    ...
};
```

**Lock granularity is the thing being tested.** The rule: lock the smallest unit that the race is actually about. The race is over one seat, so the lock belongs on one seat. Saying "a global lock would be correct but would serialise unrelated bookings, so I'll lock per seat" is a complete, senior-sounding answer in one sentence.

**`tryHold()` — the atomic heart of the whole design.** Check and claim inside a single lock, so no other thread can observe the seat between the two. Note the first line inside the lock: a lapsed hold is reclaimed *here*, lazily, exactly like the token bucket's lazy refill in Q11.

```
bool tryHold(const string& user) {
    lock_guard<mutex> lock(m);                       // check and claim are ONE step
    auto now = chrono::steady_clock::now();
    if (status == SeatStatus::Held && now > holdExpiry)
        status = SeatStatus::Available;              // lazy expiry: no sweeper thread needed
    if (status != SeatStatus::Available) return false;
    status     = SeatStatus::Held;
    heldBy     = user;
    holdExpiry = now + chrono::minutes(5);
    return true;
}
```

Reclaiming expired holds on read rather than with a background job is worth a sentence: a sweeper scanning millions of seats every few seconds burns CPU on seats nobody is looking at, while this costs one comparison on the only path that cares. The trade-off is that a seat can *look* held to a query that never calls `tryHold` — fixable by doing the same check in the read path.

**Checkpoint.** No path reads `status` outside the lock. `confirm` verifies `heldBy == user`, so a stranger cannot confirm your hold. `release` only downgrades `Held` — never `Booked`, or a confirmed booking could be silently cancelled.

**`book()` — all-or-nothing across several seats.** A family wants four seats together: three succeeding and one failing is worse than failing outright. So hold them one by one, and the moment one refuses, release everything already held and return nothing.

```
optional<string> book(vector<ShowSeat*>& seats, const string& user) {
    vector<ShowSeat*> held;
    for (auto* s : seats) {
        if (!s->tryHold(user)) {
            for (auto* h : held) h->release();      // ROLL BACK — this is the important bit
            return nullopt;
        }
        held.push_back(s);
    }
    // ... payment runs here; on failure, release everything and return nullopt
    for (auto* s : held) s->confirm(user);
    return "BKNG-" + to_string(++seq);
}
```

**This is atomicity built by hand, and you should name it as such.** Hold-all, then commit-all, with compensation on failure — the same shape as a database transaction, and the same shape as the two-phase `canDispense`/`dispense` in the ATM. Once you see that pattern you will reach for it every time an operation spans several independent resources.

**The deadlock question is coming.** "Two bookings want seats A1 and A2 in opposite orders — can they deadlock?" With this code, no: each `tryHold` takes one lock and releases it before the next, so no thread ever holds two locks at once. Worst case both roll back and retry. If you *did* need to hold several locks simultaneously, the fix is a global ordering — always lock seats in ascending id — or `std::scoped_lock`, which takes several locks deadlock-free. Have that ready; it gets asked.

**Know where this breaks at scale.** A mutex only coordinates threads in *one process*. Ten booking servers each have their own `ShowSeat` objects and their own locks, and the double-booking is back. The real answer moves the claim into the shared store: a conditional update — `UPDATE seats SET status='HELD' WHERE id=? AND status='AVAILABLE'`, then check rows-affected — or a Redis `SET NX` with a TTL, which gives you the hold and its expiry in one operation. One sentence, and it turns a good answer into a system-design-aware one.

##### Clean C++ (the concurrency core)

```
#include <bits/stdc++.h>
using namespace std;

enum class SeatStatus { Available, Held, Booked };

class ShowSeat {
    string id;
    SeatStatus status = SeatStatus::Available;
    string heldBy;
    chrono::steady_clock::time_point holdExpiry;
    mutex m;
public:
    ShowSeat(string id) : id(move(id)) {}

    // Atomically try to hold this seat. Returns false if someone else has it.
    bool tryHold(const string& user) {
        lock_guard<mutex> lock(m);
        auto now = chrono::steady_clock::now();
        if (status == SeatStatus::Held && now > holdExpiry) status = SeatStatus::Available; // hold lapsed
        if (status != SeatStatus::Available) return false;
        status = SeatStatus::Held; heldBy = user;
        holdExpiry = now + chrono::minutes(5);
        return true;
    }
    bool confirm(const string& user) {
        lock_guard<mutex> lock(m);
        if (status == SeatStatus::Held && heldBy == user) { status = SeatStatus::Booked; return true; }
        return false;
    }
    void release() {
        lock_guard<mutex> lock(m);
        if (status == SeatStatus::Held) status = SeatStatus::Available;
    }
};

class BookingService {
    atomic<int> seq{0};                          // unique booking ids without a lock
public:
    // 1) hold ALL seats (all-or-nothing)  2) pay  3) confirm; release on any failure
    optional<string> book(vector<ShowSeat*>& seats, const string& user) {
        vector<ShowSeat*> held;
        for (auto* s : seats) {
            if (!s->tryHold(user)) {             // someone grabbed one -> roll back
                for (auto* h : held) h->release();
                return nullopt;
            }
            held.push_back(s);
        }
        // ... run PaymentStrategy here; if it fails: release all held seats, return nullopt
        for (auto* s : held) s->confirm(user);
        return "BKNG-" + to_string(++seq);
    }
};
```

##### Run it yourself

Two tests. The first proves rollback: a partly-successful booking must leave *no* seats held. The second is the one that matters — eight real threads racing for a single seat, which is the exact scenario the whole design exists to survive.

```
int main() {
    BookingService svc;
    ShowSeat a1("A1"), a2("A2"), a3("A3");

    vector<ShowSeat*> pair1 { &a1, &a2 };
    auto r1 = svc.book(pair1, "alice");
    cout << "alice books A1+A2 : " << (r1 ? *r1 : "FAILED") << "\n";

    vector<ShowSeat*> pair2 { &a3, &a2 };          // A3 is free, A2 is already booked
    auto r2 = svc.book(pair2, "riya");
    cout << "riya books A3+A2     : " << (r2 ? *r2 : "FAILED") << "\n";

    vector<ShowSeat*> one3 { &a3 };                // did the failure release A3?
    auto r3 = svc.book(one3, "sam");
    cout << "sam books A3         : " << (r3 ? *r3 : "FAILED") << "\n";

    // ---- the real test: 8 threads, 1 seat ----
    ShowSeat hot("H1");
    atomic<int> winners{0};
    vector<thread> threads;
    for (int i = 0; i < 8; ++i)
        threads.emplace_back([&, i] {
            vector<ShowSeat*> one { &hot };
            if (svc.book(one, "user" + to_string(i))) ++winners;
        });
    for (auto& t : threads) t.join();

    cout << "8 threads raced for 1 seat -> winners = " << winners << "\n";
    return 0;
}
```

**Output** (compile with `g++ -std=c++17 -pthread`)
`alice books A1+A2 : BKNG-1`
`riya books A3+A2 : FAILED`
`sam books A3 : BKNG-2`  ← A3 was released by the rollback
`8 threads raced for 1 seat -> winners = 1`
The third line proves the compensation logic: riya's booking held A3 before it discovered A2 was gone, and A3 came back to the pool rather than being stranded. The last line is the one to run repeatedly — it is **always** 1. Delete the `lock_guard` from `tryHold`, rerun it a few times, and you will start seeing 2 and 3. That is the bug, made visible.

**The money answer to say out loud:** "Each seat's transition is atomic under a lock (or a DB row-lock / optimistic version check). Booking holds all seats all-or-nothing, and the hold expires so a stalled payment doesn't lock seats forever."

**Follow-up 1 — "Distributed, not one process."** Use a DB transaction with `SELECT … FOR UPDATE` or an optimistic version column; or a Redis lock per seat with TTL = hold time.

**Follow-up 2 — "Payment methods + lifecycle."** `PaymentStrategy` (card/UPI/wallet); booking State: Created→Held→Paid→Confirmed/Cancelled.

**Follow-up 3 — "Search shows."** Indexes: city→cinemas, movie→shows, plus time filtering.

Hard

## Design Splitwise

Split algorithms as Strategy + a balance sheet + settle-up.

##### How to think

**Nouns:** user, group, expense, split, balance sheet. **Verbs:** addExpense, owes, settleUp.

**What varies?** how an expense is divided — equal / exact / percentage → **Strategy** returning a list of `{user, amount}`.

**Data choice:** keep a `balances[a][b]` map = how much a owes b. Every expense updates it symmetrically.

##### UML

Each expense is divided by a SplitStrategy (equal / exact / percent); the manager only updates the balance sheet.

##### Build order — what to type, and in what order

The right problem to finish on, because it is the only one where the **data structure choice is the entire design**. Get the balance representation right and everything else is fifteen lines; get it wrong and no amount of good class structure saves you.

**The decision, made before any typing.** How do you store who owes whom? The naive model is a list of every expense, and computing "what does Sam owe me?" then means replaying all history — O(number of expenses) for a question asked constantly. The right model is a **running balance matrix**: `balances[a][b]` = how much a owes b, updated once when an expense is added and read in O(1) forever after. You are trading a little write-time work for enormous read-time savings, which is the correct trade for a screen people refresh constantly. Say that trade-off out loud — it is the same instinct as choosing a prefix-sum array over recomputing ranges.

**`Split`, then the strategy interface.** A split is who-owes-how-much, so it is a two-field struct. What varies is *how the bill is divided* — equally, by percentage, by exact amounts, by shares — and that is a textbook Strategy.

```
struct Split { string userId; double amount; };

class SplitStrategy {
public:
    virtual ~SplitStrategy() = default;
    virtual vector<Split> split(double total, const vector<string>& users,
                                const vector<double>& params) = 0;
};
```

The `params` vector is the compromise worth flagging yourself before the interviewer does: `EqualSplit` ignores it, `PercentSplit` reads percentages from it, `ExactSplit` reads amounts. It keeps one signature for all strategies, at the cost of the parameter meaning something different in each — not beautiful, but the honest alternative is a strategy hierarchy with different construction, and you should say which trade you are making rather than hoping nobody notices.

**`addExpense` — and update *both* directions.** Every split writes two cells: the debtor owes the payer, and the payer is owed by the debtor. Keeping the matrix antisymmetric is what makes every later query trivial.

```
for (auto& s : strat.split(total, users, params)) {
    if (s.userId == paidBy) continue;         // the payer's own share isn't a debt
    balances[s.userId][paidBy] += s.amount;
    balances[paidBy][s.userId] -= s.amount;   // mirror, with the opposite sign
}
```

**Two bugs live in these four lines.** Forgetting the `continue` makes the payer owe themselves their own share — every balance is then wrong by exactly one share, which is maddening to find. And writing only one direction means `owes(a,b)` and `owes(b,a)` disagree, so debts silently vanish when they should cancel. Type them as a pair, always.

**`netPositions()` — collapse the matrix to one number per person.** Sum each person's row. Because the matrix is antisymmetric, that single number is their whole financial position: positive means they owe the group, negative means the group owes them, and the sum across everyone is always zero. Checking that it sums to zero is a genuinely good self-test to mention.

**`settle()` — the algorithm the question is really about.** Three friends can easily end up with six separate debts. Nobody wants to make six bank transfers. Minimise them: pull out the debtors and the creditors, sort both by size, and repeatedly have the biggest debtor pay the biggest creditor as much as possible. Each transfer zeroes at least one person out, so the plan is at most n−1 transfers.

```
while (i < debtors.size() && j < creditors.size()) {
    double pay = min(debtors[i].second, creditors[j].second);
    plan.push_back({ debtors[i].first, creditors[j].first, pay });
    debtors[i].second   -= pay;
    creditors[j].second -= pay;
    if (debtors[i].second   < 0.005) ++i;      // settled — move to the next debtor
    if (creditors[j].second < 0.005) ++j;      // paid off — move to the next creditor
}
```

**Be honest that this is a heuristic, because that honesty is worth marks.** Finding the true minimum number of transfers is **NP-hard** — it reduces to partitioning the balances into zero-sum subsets, and each subset you find saves a transfer. Greedy does not always find the optimum, but it always fully settles everyone and never exceeds n−1 transfers, which is more than good enough. Saying "the exact version is NP-hard so I'll take the greedy approximation, which is at most n−1 transfers" is a far better answer than presenting greedy as optimal and being caught.

**The floating-point point, which is small and high-signal.** Notice the comparisons are against `0.005`, not `0`. Splitting ₹100 three ways gives 33.333… and the residue will never compare equal to zero. The real fix for a money system is to **store integer paise and never use `double` at all**. Volunteering that — "in production I'd hold this as an integer minor unit; doubles and money don't mix" — is the kind of detail that makes an interviewer write something down.

##### Clean C++

```
#include <bits/stdc++.h>
using namespace std;

struct Split { string userId; double amount; };

class SplitStrategy {                        // how to divide a bill
public:
    virtual vector<Split> split(double total, const vector<string>& users,
                                const vector<double>& params) = 0;
    virtual ~SplitStrategy() = default;
};
class EqualSplit : public SplitStrategy {
public:
    vector<Split> split(double total, const vector<string>& users,
                        const vector<double>&) override {
        vector<Split> res; double each = total / users.size();
        for (auto& u : users) res.push_back({u, each});
        return res;
    }
};   // PercentSplit / ExactSplit are analogous (use params)

struct Transfer { string from, to; double amount; };

class ExpenseManager {
    // balances[a][b] = how much a owes b. Kept antisymmetric: balances[b][a] == -balances[a][b]
    unordered_map<string, unordered_map<string, double>> balances;
public:
    void addExpense(const string& paidBy, double total, const vector<string>& users,
                    SplitStrategy& strat, const vector<double>& params) {
        for (auto& s : strat.split(total, users, params)) {
            if (s.userId == paidBy) continue;         // you never owe yourself
            balances[s.userId][paidBy] += s.amount;   // this user owes the payer
            balances[paidBy][s.userId] -= s.amount;   // ...and the payer is owed by them
        }
    }
    double owes(const string& a, const string& b) { return balances[a][b]; }

    // Net position per person: > 0 means they owe overall, < 0 means they are owed.
    unordered_map<string, double> netPositions() const {
        unordered_map<string, double> net;
        for (const auto& row : balances) {
            double sum = 0;
            for (const auto& cell : row.second) sum += cell.second;
            net[row.first] = sum;
        }
        return net;
    }

    // Settle up: greedily make the biggest debtor pay the biggest creditor.
    vector<Transfer> settle() const {
        vector<pair<string, double>> debtors, creditors;
        for (const auto& p : netPositions()) {
            if (p.second >  0.005) debtors.push_back({ p.first,  p.second });
            if (p.second < -0.005) creditors.push_back({ p.first, -p.second });
        }
        auto biggestFirst = [](const auto& x, const auto& y) {
            return x.second != y.second ? x.second > y.second : x.first < y.first;
        };
        sort(debtors.begin(),   debtors.end(),   biggestFirst);
        sort(creditors.begin(), creditors.end(), biggestFirst);

        vector<Transfer> plan;
        size_t i = 0, j = 0;
        while (i < debtors.size() && j < creditors.size()) {
            double pay = min(debtors[i].second, creditors[j].second);
            plan.push_back({ debtors[i].first, creditors[j].first, pay });
            debtors[i].second   -= pay;
            creditors[j].second -= pay;
            if (debtors[i].second   < 0.005) ++i;    // this debtor is square
            if (creditors[j].second < 0.005) ++j;    // this creditor is paid off
        }
        return plan;
    }
};
```

##### Run it yourself

Three friends, two expenses, six individual debts — collapsed into a single payment.

```
int main() {
    ExpenseManager mgr;
    EqualSplit equal;
    vector<string> all { "alice", "riya", "sam" };

    mgr.addExpense("alice", 3000, all, equal, {});   // alice pays for dinner
    mgr.addExpense("riya",     1500, all, equal, {});   // riya pays for the cab

    cout << fixed << setprecision(2);
    cout << "riya owes alice : " << mgr.owes("riya", "alice") << "\n";
    cout << "sam  owes alice : " << mgr.owes("sam",  "alice") << "\n";
    cout << "sam  owes riya     : " << mgr.owes("sam",  "riya")     << "\n";

    cout << "-- settle up --\n";
    for (const auto& t : mgr.settle())
        cout << "  " << t.from << " pays " << t.to << " " << t.amount << "\n";
    return 0;
}
```

**Output**
`riya owes alice : 500.00`  ← 1000 for dinner, less her 500 credit for the cab
`sam owes alice : 1000.00`
`sam owes riya : 500.00`
`-- settle up --`
`sam pays alice 1500.00`
That last line is the payoff and it is worth walking through. Riya owes alice 500 and sam owes riya 500 — those cancel exactly, so riya drops out of the settlement entirely and makes no payment at all. Three separate debts become **one** transfer. Notice also that riya's 500 debt was never explicitly cancelled anywhere in the code; it fell out of summing her row to zero.

**Follow-up 1 — "Minimise settle-up transactions."** Compute each person's net balance, then greedily match the biggest creditor with the biggest debtor using two heaps — a classic reduction.

**Follow-up 2 — "Notify on new expense."** Observer over group members.

**Follow-up 3 — "Multiple currencies."** Store currency per expense + a conversion service.

PHASE 7

## Cheat sheet + practice bank

### The pipeline, on one line

**Clarify → Nouns(classes)+Verbs(methods)+fixed-sets(enums) → is-a/has-a → find-what-varies(Strategy/State) → draw UML → translate box-by-box → code happy path → refine (patterns, edge cases, tests, concurrency).**

### UML → code, at a glance

|  |  |  |
| --- | --- | --- |
| class box | → | `class Foo {};` |
| - attr | → | private member |
| + method() | → | public function |
| «interface» | → | `virtual … = 0;` + virtual dtor |
| «enum» | → | `enum class` |
| ──▷ inheritance | → | `: public Base` |
| ◆── composition | → | value / `unique_ptr` |
| ◇── aggregation | → | `shared_ptr` |
| 1 → \* multiplicity | → | `vector<...>` |
| ⇢ dependency | → | method parameter |

### Pattern picker

| Prompt hint | Pattern |
| --- | --- |
| interchangeable algorithms (price/select/split) | Strategy |
| behaviour depends on a mode/lifecycle | State |
| create objects by type | Factory |
| one shared instance | Singleton |
| notify subscribers on change | Observer |
| optional add-ons / wrapping | Decorator |
| undo / queue actions | Command |
| request → chain of handlers | Chain of Responsibility |

### Pre-answer checklist

- Asked 4–6 clarifying questions before coding; stated scope
- Turned nouns into classes, verbs into methods, fixed sets into enums
- Said the relationships out loud (◆ owns / ◇ has / ──▷ is-a)
- Wrote APIs before bodies; chose `unique_ptr` vs `shared_ptr` deliberately
- Coded the happy path end-to-end
- Introduced a pattern only where something varies
- Covered edge cases (empty/full/invalid/concurrent) and named a test plan
- Kept talking the whole time

### C++ idioms in muscle memory

```
using namespace std;                       // interview readability
class I { public: virtual void f() = 0; virtual ~I() = default; };  // interface
enum class Status { Open, Closed };        // type-safe categories
static T& instance(){ static T t; return t; }                      // singleton
static unique_ptr<Base> create(Type t);    // factory
unique_ptr<Strategy> strategy;             // injected strategy
shared_ptr<Node> child;                    // shared ownership in a graph
mutex m; lock_guard<mutex> lock(m);        // thread-safety
```

### Practice bank (drill after the core 15)

#### Applications

Coffee Vending Machine (Decorator) · Hotel / Airline booking · Car Rental · Restaurant / Swiggy · Uber matching · Shopping cart · Stack Overflow · Digital Wallet

#### Games & utilities

Chess (piece-move Strategy) · Connect-4 · Text editor undo (Command+Memento) · KV store · Meeting-room scheduler · File system (Composite) · Traffic signal (State) · Pub/Sub broker (Observer)

**Final word:** at new-grad level you're graded on *clarity, correctness, communication* — not exotic patterns. Nail the pipeline, know Strategy/State/Factory deeply, be fluent in smart-pointer ownership, and always talk through edge cases + tests. Practice by *drawing the UML from scratch* for 3–4 of these without looking, then translating to code. That's the whole skill. Good luck!

PHASE 8
