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
  Receipt,
  CheckCircle2,
  Clock,
  XCircle,
  DollarSign,
  Users,
} from "lucide-react"

interface Reimbursement {
  id: string
  employeeName: string
  employeeNumber: string
  category: "travel" | "supplies" | "meals" | "software" | "other"
  description: string
  amount: number
  dateSubmitted: string
  dateIncurred: string
  status: "pending" | "approved" | "denied" | "paid"
  payPeriod: string | null
}

const SAMPLE_REIMBURSEMENTS: Reimbursement[] = [
  { id: "1", employeeName: "Aliza Doe", employeeNumber: "1", category: "travel", description: "Client site visit - Smith Residence", amount: 125.50, dateSubmitted: "02/03/2026", dateIncurred: "02/02/2026", status: "pending", payPeriod: null },
  { id: "2", employeeName: "Beth Smith", employeeNumber: "2", category: "supplies", description: "Fabric samples for Johnson Office", amount: 89.99, dateSubmitted: "02/01/2026", dateIncurred: "01/30/2026", status: "pending", payPeriod: null },
  { id: "3", employeeName: "Carol Jones", employeeNumber: "3", category: "software", description: "AutoCAD monthly subscription", amount: 250.00, dateSubmitted: "01/28/2026", dateIncurred: "01/27/2026", status: "approved", payPeriod: "02/03/2026 - 02/16/2026" },
  { id: "4", employeeName: "Diana Miller", employeeNumber: "4", category: "meals", description: "Client lunch - Thompson Estate", amount: 78.45, dateSubmitted: "01/25/2026", dateIncurred: "01/24/2026", status: "approved", payPeriod: "02/03/2026 - 02/16/2026" },
  { id: "5", employeeName: "Aliza Doe", employeeNumber: "1", category: "travel", description: "Mileage to Park Avenue Condo", amount: 45.00, dateSubmitted: "01/22/2026", dateIncurred: "01/21/2026", status: "paid", payPeriod: "01/20/2026 - 02/02/2026" },
  { id: "6", employeeName: "Beth Smith", employeeNumber: "2", category: "supplies", description: "Paint samples and swatches", amount: 34.99, dateSubmitted: "01/18/2026", dateIncurred: "01/17/2026", status: "paid", payPeriod: "01/20/2026 - 02/02/2026" },
  { id: "7", employeeName: "Carol Jones", employeeNumber: "3", category: "other", description: "Parking garage - client meeting", amount: 28.00, dateSubmitted: "01/15/2026", dateIncurred: "01/14/2026", status: "paid", payPeriod: "01/20/2026 - 02/02/2026" },
  { id: "8", employeeName: "Diana Miller", employeeNumber: "4", category: "meals", description: "Team lunch", amount: 156.80, dateSubmitted: "01/10/2026", dateIncurred: "01/09/2026", status: "denied", payPeriod: null },
]

function getCategoryLabel(category: Reimbursement["category"]) {
  switch (category) {
    case "travel": return "Travel"
    case "supplies": return "Supplies"
    case "meals": return "Meals"
    case "software": return "Software"
    case "other": return "Other"
  }
}

function getStatusConfig(status: Reimbursement["status"]) {
  switch (status) {
    case "approved":
      return { icon: CheckCircle2, label: "Approved", color: "text-accent" }
    case "pending":
      return { icon: Clock, label: "Pending", color: "text-muted-foreground" }
    case "denied":
      return { icon: XCircle, label: "Denied", color: "text-destructive" }
    case "paid":
      return { icon: CheckCircle2, label: "Paid", color: "text-accent" }
  }
}

export function ReimbursementsContent() {
  const [searchQuery, setSearchQuery] = useState("")
  const [activeTab, setActiveTab] = useState("all")

  const filtered = SAMPLE_REIMBURSEMENTS.filter((req) => {
    const matchesSearch =
      !searchQuery ||
      req.employeeName.toLowerCase().includes(searchQuery.toLowerCase()) ||
      req.description.toLowerCase().includes(searchQuery.toLowerCase())

    const matchesTab =
      activeTab === "all" ||
      (activeTab === "pending" && req.status === "pending") ||
      (activeTab === "approved" && req.status === "approved") ||
      (activeTab === "paid" && req.status === "paid") ||
      (activeTab === "denied" && req.status === "denied")

    return matchesSearch && matchesTab
  })

  const pendingCount = SAMPLE_REIMBURSEMENTS.filter((r) => r.status === "pending").length
  const pendingTotal = SAMPLE_REIMBURSEMENTS.filter((r) => r.status === "pending").reduce((a, r) => a + r.amount, 0)
  const approvedTotal = SAMPLE_REIMBURSEMENTS.filter((r) => r.status === "approved").reduce((a, r) => a + r.amount, 0)
  const paidTotal = SAMPLE_REIMBURSEMENTS.filter((r) => r.status === "paid").reduce((a, r) => a + r.amount, 0)

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-foreground">Reimbursements</h1>
        <p className="mt-1 text-muted-foreground">
          Manage employee reimbursement requests from Monday.com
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
              <p className="text-xs text-muted-foreground">Pending</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
              <DollarSign className="h-5 w-5 text-primary" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">${pendingTotal.toFixed(2)}</p>
              <p className="text-xs text-muted-foreground">Pending Amount</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent/10">
              <CheckCircle2 className="h-5 w-5 text-accent" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">${approvedTotal.toFixed(2)}</p>
              <p className="text-xs text-muted-foreground">Approved (Next Payroll)</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
              <Receipt className="h-5 w-5 text-muted-foreground" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">${paidTotal.toFixed(2)}</p>
              <p className="text-xs text-muted-foreground">Paid Out</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="flex flex-col gap-1.5">
        <Label className="text-xs text-muted-foreground">Search</Label>
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search by employee or description..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-9"
          />
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="all">All</TabsTrigger>
          <TabsTrigger value="pending">
            Pending
            {pendingCount > 0 && (
              <span className="ml-1.5 flex h-5 w-5 items-center justify-center rounded-full bg-primary text-[10px] font-bold text-primary-foreground">
                {pendingCount}
              </span>
            )}
          </TabsTrigger>
          <TabsTrigger value="approved">Approved</TabsTrigger>
          <TabsTrigger value="paid">Paid</TabsTrigger>
          <TabsTrigger value="denied">Denied</TabsTrigger>
        </TabsList>

        <TabsContent value={activeTab}>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Reimbursement Requests</CardTitle>
              <CardDescription>{filtered.length} requests</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left">
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Employee</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Description</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Category</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Amount</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Date</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Status</th>
                      <th className="pb-3 font-medium text-muted-foreground">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map((req) => {
                      const statusConfig = getStatusConfig(req.status)
                      const StatusIcon = statusConfig.icon
                      return (
                        <tr key={req.id} className="border-b last:border-0">
                          <td className="py-3 pr-4">
                            <div className="flex items-center gap-3">
                              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-muted text-xs font-semibold text-muted-foreground">
                                {req.employeeName.split(" ").map((n) => n[0]).join("")}
                              </div>
                              <span className="font-medium text-foreground">{req.employeeName}</span>
                            </div>
                          </td>
                          <td className="py-3 pr-4 text-foreground">{req.description}</td>
                          <td className="py-3 pr-4">
                            <Badge variant="secondary" className="text-xs">
                              {getCategoryLabel(req.category)}
                            </Badge>
                          </td>
                          <td className="py-3 pr-4 font-medium text-foreground">${req.amount.toFixed(2)}</td>
                          <td className="py-3 pr-4 text-foreground">{req.dateIncurred}</td>
                          <td className="py-3 pr-4">
                            <div className="flex items-center gap-1.5">
                              <StatusIcon className={`h-3.5 w-3.5 ${statusConfig.color}`} />
                              <span className="text-foreground">{statusConfig.label}</span>
                            </div>
                          </td>
                          <td className="py-3">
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
                            {req.status === "approved" && (
                              <span className="text-xs text-muted-foreground">
                                Next: {req.payPeriod}
                              </span>
                            )}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
