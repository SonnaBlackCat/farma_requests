"""НАЇВНА версія модуля заявок (стан «до» рефакторингу).

Навмисно містить антипатерни — див. README.md:
  * God Object  — один клас валідує, рахує ціну, зберігає, шле сповіщення, логує;
  * Copy-paste  — три майже однакові гілки if/elif;
  * Magic numbers — 1/2/3, 30/90/10, 12.5, 5, 25 тощо без назв.
"""


class RequestManager:
    def __init__(self):
        self.requests = {}
        self.next_id = 1
        self.log = []
        self.outbox = []

    def create(self, t, data):
        if t == 1:
            if not data.get("patient") or not data.get("drug"):
                raise ValueError("patient and drug are required")
            q = data.get("quantity", 0)
            if q < 1 or q > 30:
                raise ValueError("quantity must be between 1 and 30")
            price = q * 12.5 + 5
            priority = 5
            name = "NEW_PRESCRIPTION"
        elif t == 2:
            if not data.get("patient") or not data.get("drug"):
                raise ValueError("patient and drug are required")
            if not data.get("prescription_id"):
                raise ValueError("prescription_id is required")
            q = data.get("quantity", 0)
            if q < 1 or q > 90:
                raise ValueError("quantity must be between 1 and 90")
            price = q * 10.0 + 2
            priority = 3
            name = "REFILL"
        elif t == 3:
            if not data.get("patient") or not data.get("drug"):
                raise ValueError("patient and drug are required")
            if not data.get("doctor"):
                raise ValueError("doctor is required")
            q = data.get("quantity", 0)
            if q < 1 or q > 10:
                raise ValueError("quantity must be between 1 and 10")
            price = q * 12.5 + 25
            priority = 1
            name = "URGENT"
        else:
            raise ValueError("unknown request type")

        rid = self.next_id
        self.next_id += 1
        self.requests[rid] = {
            "id": rid,
            "type": name,
            "code": t,
            "patient": data["patient"],
            "drug": data["drug"],
            "quantity": q,
            "price": price,
            "priority": priority,
            "status": "NEW",
        }
        self.log.append(f"created {rid} {name}")
        self.outbox.append(
            f"Request #{rid} ({name}) for {data['patient']} accepted, price {price:.2f}"
        )
        return rid

    def approve(self, rid):
        r = self.requests[rid]
        if r["status"] != "NEW":
            raise ValueError(f"request {rid} is not NEW")
        r["status"] = "APPROVED"
        self.log.append(f"approved {rid}")
        self.outbox.append(f"Request #{rid} approved")
        if r["code"] == 3:
            self.outbox.append(f"PAGER: urgent request #{rid} for {r['drug']} approved")

    def reject(self, rid, reason):
        r = self.requests[rid]
        if r["status"] != "NEW":
            raise ValueError(f"request {rid} is not NEW")
        r["status"] = "REJECTED"
        self.log.append(f"rejected {rid}")
        self.outbox.append(f"Request #{rid} rejected: {reason}")

    def summary(self, rid):
        r = self.requests[rid]
        return {k: r[k] for k in
                ("id", "type", "patient", "drug", "quantity", "price", "priority", "status")}
