"use client"

import { useState, useMemo } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  Search,
  Users,
  UserPlus,
  Briefcase,
  Clock,
  Mail,
  Phone,
} from "lucide-react"

interface Employee {
  id: string
  employeeNumber: string
  firstName: string
  lastName: string
  email: string
  phone: string
  role: "designer" | "senior-designer" | "project-manager" | "admin" | "intern"
  department: string
  status: "active" | "inactive"
  hireDate: string
  payType: "hourly" | "salary"
  rate: number
  manager: string
}

const SAMPLE_EMPLOYEES: Employee[] = [
  { id: "1", employeeNumber: "1", firstName: "Aliza", lastName: "Doe", email: "aliza@ssd.com", phone: "(212) 555-0101", role: "senior-designer", department: "Design", status: "active", hireDate: "03/15/2021", payType: "hourly", rate: 45.00, manager: "Susan Strauss" },
  { id: "2", employeeNumber: "2", firstName: "Beth", lastName: "Smith", email: "beth@ssd.com", phone: "(212) 555-0102", role: "designer", department: "Design", status: "active", hireDate: "06/01/2022", payType: "hourly", rate: 38.00, manager: "Susan Strauss" },
  { id: "3", employeeNumber: "3", firstName: "Carol", lastName: "Jones", email: "carol@ssd.com", phone: "(212) 555-0103", role: "designer", department: "Design", status: "active", hireDate: "09/12/2022", payType: "hourly", rate: 35.00, manager: "Aliza Doe" },
  { id: "4", employeeNumber: "4", firstName: "Diana", lastName: "Miller", email: "diana@ssd.com", phone: "(212) 555-0104", role: "designer", department: "Design", status: "active", hireDate: "01/08/2023", payType: "hourly", rate: 35.00, manager: "Aliza Doe" },
  { id: "5", employeeNumber: "5", firstName: "Eva", lastName: "Chen", email: "eva@ssd.com", phone: "(212) 555-0105", role: "project-manager", department: "Operations", status: "active", hireDate: "11/01/2020", payType: "salary", rate: 85000, manager: "Susan Strauss" },
  { id: "6", employeeNumber: "6", firstName: "Frank", lastName: "Rivera", email: "frank@ssd.com", phone: "(212) 555-0106", role: "intern", department: "Design", status: "active", hireDate: "01/06/2026", payType: "hourly", rate: 20.00, manager: "Beth Smith" },
  { id: "7", employeeNumber: "7", firstName: "Grace", lastName: "Park", email: "grace@ssd.com", phone: "(212) 555-0107", role: "admin", department: "Operations", status: "active", hireDate: "08/15/2021", payType: "salary", rate: 65000, manager: "Susan Strauss" },
  { id: "8", employeeNumber: "8", firstName: "Hannah", lastName: "Lee", email: "hannah@ssd.com", phone: "(212) 555-0108", role: "designer", department: "Design", status: "inactive", hireDate: "04/01/2023", payType: "hourly", rate: 32.00, manager: "Aliza Doe" },
]

function getRoleLabel(role: Employee["role"]) {
  switch (role) {
    case "senior-designer": return "Senior Designer"
    case "designer": return "Designer"
    case "project-manager": return "Project Manager"
    case "admin": return "Admin"
    case "intern": return "Intern"
  }
}

export function EmployeesContent() {
  const [searchQuery, setSearchQuery] = useState("")
  const [showInactive, setShowInactive] = useState(false)

  const filtered = useMemo(() => {
    return SAMPLE_EMPLOYEES.filter((emp) => {
      const matchesSearch =
        !searchQuery ||
        `${emp.firstName} ${emp.lastName}`.toLowerCase().includes(searchQuery.toLowerCase()) ||
        emp.email.toLowerCase().includes(searchQuery.toLowerCase()) ||
        getRoleLabel(emp.role).toLowerCase().includes(searchQuery.toLowerCase())

      const matchesStatus = showInactive || emp.status === "active"

      return matchesSearch && matchesStatus
    })
  }, [searchQuery, showInactive])

  const activeCount = SAMPLE_EMPLOYEES.filter((e) => e.status === "active").length
  const inactiveCount = SAMPLE_EMPLOYEES.filter((e) => e.status === "inactive").length
  const hourlyCount = SAMPLE_EMPLOYEES.filter((e) => e.status === "active" && e.payType === "hourly").length
  const salaryCount = SAMPLE_EMPLOYEES.filter((e) => e.status === "active" && e.payType === "salary").length

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-foreground">Employees</h1>
          <p className="mt-1 text-muted-foreground">
            Manage employee records synced from Fingercheck
          </p>
        </div>
        <Button>
          <UserPlus className="mr-2 h-4 w-4" />
          Add Employee
        </Button>
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
              <Users className="h-5 w-5 text-primary" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{activeCount}</p>
              <p className="text-xs text-muted-foreground">Active Employees</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
              <Users className="h-5 w-5 text-muted-foreground" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{inactiveCount}</p>
              <p className="text-xs text-muted-foreground">Inactive</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent/10">
              <Clock className="h-5 w-5 text-accent" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{hourlyCount}</p>
              <p className="text-xs text-muted-foreground">Hourly</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent/10">
              <Briefcase className="h-5 w-5 text-accent" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{salaryCount}</p>
              <p className="text-xs text-muted-foreground">Salary</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="flex flex-wrap items-end gap-4">
        <div className="flex flex-1 flex-col gap-1.5">
          <Label className="text-xs text-muted-foreground">Search</Label>
          <div className="relative max-w-md">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search by name, email, or role..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9"
            />
          </div>
        </div>
        <Button
          variant={showInactive ? "secondary" : "outline"}
          size="sm"
          onClick={() => setShowInactive(!showInactive)}
        >
          {showInactive ? "Showing All" : "Show Inactive"}
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Employee Directory</CardTitle>
          <CardDescription>{filtered.length} employees</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-2">
            {filtered.map((emp) => (
              <div key={emp.id} className="flex items-start gap-4 rounded-lg border p-4">
                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-primary/10 text-sm font-semibold text-primary">
                  {emp.firstName[0]}{emp.lastName[0]}
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h4 className="font-semibold text-foreground">
                      {emp.firstName} {emp.lastName}
                    </h4>
                    <Badge
                      variant={emp.status === "active" ? "default" : "secondary"}
                      className="text-xs"
                    >
                      {emp.status === "active" ? "Active" : "Inactive"}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground">{getRoleLabel(emp.role)}</p>
                  <div className="mt-2 flex flex-col gap-1">
                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                      <Mail className="h-3 w-3" />
                      <span>{emp.email}</span>
                    </div>
                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                      <Phone className="h-3 w-3" />
                      <span>{emp.phone}</span>
                    </div>
                  </div>
                  <div className="mt-2 flex items-center gap-3 text-xs text-muted-foreground">
                    <span>
                      {emp.payType === "hourly"
                        ? `$${emp.rate.toFixed(2)}/hr`
                        : `$${emp.rate.toLocaleString()}/yr`}
                    </span>
                    <span>Hired {emp.hireDate}</span>
                    <span>Mgr: {emp.manager}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
