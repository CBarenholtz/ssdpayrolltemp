"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Search,
  CalendarDays,
  CheckCircle2,
  Clock,
  XCircle,
  AlertTriangle,
  Users,
} from "lucide-react"

interface PTORequest {
  id: string
  employeeName: string
  employeeNumber: string
  type: "vacation" | "sick" | "personal" | "bereavement"
  startDate: string
  endDate: string
  totalDays: number
  status: "pending" | "approved" | "denied"
  reason: string
  submittedDate: string
}

const SAMPLE_PTO: PTORequest[] = [
  { id: "1", employeeName: "Aliza Doe", employeeNumber: "1", type: "vacation", startDate: "02/16/2026", endDate: "02/20/2026", totalDays: 5, status: "pending", reason: "Family vacation", submittedDate: "02/01/2026" },
  { id: "2", employeeName: "Beth Smith", employeeNumber: "2", type: "sick", startDate: "02/10/2026", endDate: "02/10/2026", totalDays: 1, status: "approved", reason: "Doctor appointment", submittedDate: "02/08/2026" },
  { id: "3", employeeName: "Carol Jones", employeeNumber: "3", type: "personal", startDate: "02/13/2026", endDate: "02/13/2026", totalDays: 1, status: "approved", reason: "Personal matter", submittedDate: "02/05/2026" },
  { id: "4", employeeName: "Diana Miller", employeeNumber: "4", type: "vacation", startDate: "03/02/2026", endDate: "03/06/2026", totalDays: 5, status: "pending", reason: "Spring break trip", submittedDate: "02/09/2026" },
  { id: "5", employeeName: "Aliza Doe", employeeNumber: "1", type: "personal", startDate: "01/19/2026", endDate: "01/19/2026", totalDays: 1, status: "approved", reason: "Moving day", submittedDate: "01/12/2026" },
  { id: "6", employeeName: "Beth Smith", employeeNumber: "2", type: "vacation", startDate: "12/23/2025", endDate: "12/31/2025", totalDays: 7, status: "approved", reason: "Holiday time off", submittedDate: "12/01/2025" },
  { id: "7", employeeName: "Carol Jones", employeeNumber: "3", type: "sick", startDate: "01/06/2026", endDate: "01/07/2026", totalDays: 2, status: "approved", reason: "Flu", submittedDate: "01/06/2026" },
  { id: "8", employeeName: "Diana Miller", employeeNumber: "4", type: "bereavement", startDate: "01/14/2026", endDate: "01/16/2026", totalDays: 3, status: "denied", reason: "Incorrectly categorized - resubmitted", submittedDate: "01/12/2026" },
]

function getTypeColor(type: PTORequest["type"]) {
  switch (type) {
    case "vacation":
      return "default"
    case "sick":
      return "secondary"
    case "personal":
      return "outline"
    case "bereavement":
      return "secondary"
  }
}

function getStatusIcon(status: PTORequest["status"]) {
  switch (status) {
    case "approved":
      return CheckCircle2
    case "pending":
      return Clock
    case "denied":
      return XCircle
  }
}

function getStatusColor(status: PTORequest["status"]) {
  switch (status) {
    case "approved":
      return "text-accent"
    case "pending":
      return "text-muted-foreground"
    case "denied":
      return "text-destructive"
  }
}

export function PTOContent() {
  const [searchQuery, setSearchQuery] = useState("")
  const [activeTab, setActiveTab] = useState("all")

  const filtered = SAMPLE_PTO.filter((req) => {
    const matchesSearch =
      !searchQuery ||
      req.employeeName.toLowerCase().includes(searchQuery.toLowerCase()) ||
      req.reason.toLowerCase().includes(searchQuery.toLowerCase())

    const matchesTab =
      activeTab === "all" ||
      (activeTab === "pending" && req.status === "pending") ||
      (activeTab === "approved" && req.status === "approved") ||
      (activeTab === "denied" && req.status === "denied")

    return matchesSearch && matchesTab
  })

  const pendingCount = SAMPLE_PTO.filter((r) => r.status === "pending").length
  const approvedCount = SAMPLE_PTO.filter((r) => r.status === "approved").length
  const totalDaysPending = SAMPLE_PTO.filter((r) => r.status === "pending").reduce((a, r) => a + r.totalDays, 0)
  const uniqueEmployees = new Set(SAMPLE_PTO.filter((r) => r.status === "pending").map((r) => r.employeeNumber)).size

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-foreground">PTO Requests</h1>
        <p className="mt-1 text-muted-foreground">
          Manage paid time off requests synced from Monday.com
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
              <Clock className="h-5 w-5 text-primary" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{pendingCount}</p>
              <p className="text-xs text-muted-foreground">Pending Requests</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent/10">
              <CheckCircle2 className="h-5 w-5 text-accent" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{approvedCount}</p>
              <p className="text-xs text-muted-foreground">Approved</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
              <CalendarDays className="h-5 w-5 text-muted-foreground" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{totalDaysPending}</p>
              <p className="text-xs text-muted-foreground">Days Pending</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
              <Users className="h-5 w-5 text-muted-foreground" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{uniqueEmployees}</p>
              <p className="text-xs text-muted-foreground">Employees Pending</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="flex flex-col gap-1.5">
        <Label className="text-xs text-muted-foreground">Search</Label>
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search by employee or reason..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-9"
          />
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="all">All Requests</TabsTrigger>
          <TabsTrigger value="pending">
            Pending
            {pendingCount > 0 && (
              <span className="ml-1.5 flex h-5 w-5 items-center justify-center rounded-full bg-primary text-[10px] font-bold text-primary-foreground">
                {pendingCount}
              </span>
            )}
          </TabsTrigger>
          <TabsTrigger value="approved">Approved</TabsTrigger>
          <TabsTrigger value="denied">Denied</TabsTrigger>
        </TabsList>

        <TabsContent value={activeTab}>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">PTO Requests</CardTitle>
              <CardDescription>{filtered.length} requests</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex flex-col gap-3">
                {filtered.map((req) => {
                  const StatusIcon = getStatusIcon(req.status)
                  return (
                    <div key={req.id} className="flex items-center gap-4 rounded-lg border p-4">
                      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-muted text-sm font-semibold text-muted-foreground">
                        {req.employeeName.split(" ").map((n) => n[0]).join("")}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <h4 className="font-medium text-foreground">{req.employeeName}</h4>
                          <Badge variant={getTypeColor(req.type)} className="text-xs capitalize">
                            {req.type}
                          </Badge>
                        </div>
                        <p className="mt-0.5 text-sm text-muted-foreground">
                          {req.startDate === req.endDate
                            ? req.startDate
                            : `${req.startDate} - ${req.endDate}`}{" "}
                          ({req.totalDays} {req.totalDays === 1 ? "day" : "days"})
                        </p>
                        <p className="mt-0.5 text-xs text-muted-foreground">{req.reason}</p>
                      </div>
                      <div className="flex items-center gap-3">
                        <div className="flex items-center gap-1.5 text-sm">
                          <StatusIcon className={`h-4 w-4 ${getStatusColor(req.status)}`} />
                          <span className="capitalize text-foreground">{req.status}</span>
                        </div>
                        {req.status === "pending" && (
                          <div className="flex items-center gap-1">
                            <Button size="sm" className="h-7 text-xs">
                              Approve
                            </Button>
                            <Button variant="outline" size="sm" className="h-7 text-xs bg-transparent">
                              Deny
                            </Button>
                          </div>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
