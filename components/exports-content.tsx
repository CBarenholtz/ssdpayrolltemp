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
  Download,
  FileSpreadsheet,
  FileText,
  ExternalLink,
  Calendar,
  CheckCircle2,
  Clock,
  AlertTriangle,
} from "lucide-react"

interface ExportRecord {
  id: string
  payPeriod: string
  dateGenerated: string
  type: "smartpay" | "design-manager" | "hours-report"
  typeLabel: string
  fileName: string
  status: "complete" | "pending" | "error"
  fileSize: string
}

const SAMPLE_EXPORTS: ExportRecord[] = [
  { id: "1", payPeriod: "01/20/2026 - 02/02/2026", dateGenerated: "02/03/2026", type: "smartpay", typeLabel: "SmartPay Import", fileName: "SmartPay_01202026_02022026.csv", status: "complete", fileSize: "24 KB" },
  { id: "2", payPeriod: "01/20/2026 - 02/02/2026", dateGenerated: "02/03/2026", type: "design-manager", typeLabel: "Design Manager", fileName: "DM_January_2026.csv", status: "complete", fileSize: "156 KB" },
  { id: "3", payPeriod: "01/20/2026 - 02/02/2026", dateGenerated: "02/03/2026", type: "hours-report", typeLabel: "Employee Hours Report", fileName: "EmployeeHoursReport_01202026_02022026.xlsx", status: "complete", fileSize: "89 KB" },
  { id: "4", payPeriod: "01/06/2026 - 01/19/2026", dateGenerated: "01/20/2026", type: "smartpay", typeLabel: "SmartPay Import", fileName: "SmartPay_01062026_01192026.csv", status: "complete", fileSize: "22 KB" },
  { id: "5", payPeriod: "01/06/2026 - 01/19/2026", dateGenerated: "01/20/2026", type: "design-manager", typeLabel: "Design Manager", fileName: "DM_January_2026_P1.csv", status: "complete", fileSize: "142 KB" },
  { id: "6", payPeriod: "01/06/2026 - 01/19/2026", dateGenerated: "01/20/2026", type: "hours-report", typeLabel: "Employee Hours Report", fileName: "EmployeeHoursReport_01062026_01192026.xlsx", status: "complete", fileSize: "85 KB" },
  { id: "7", payPeriod: "12/22/2025 - 01/05/2026", dateGenerated: "01/06/2026", type: "smartpay", typeLabel: "SmartPay Import", fileName: "SmartPay_12222025_01052026.csv", status: "complete", fileSize: "18 KB" },
  { id: "8", payPeriod: "12/22/2025 - 01/05/2026", dateGenerated: "01/06/2026", type: "design-manager", typeLabel: "Design Manager", fileName: "DM_December_2025.csv", status: "error", fileSize: "--" },
  { id: "9", payPeriod: "12/22/2025 - 01/05/2026", dateGenerated: "01/06/2026", type: "hours-report", typeLabel: "Employee Hours Report", fileName: "EmployeeHoursReport_12222025_01052026.xlsx", status: "complete", fileSize: "78 KB" },
]

function getExportIcon(type: ExportRecord["type"]) {
  switch (type) {
    case "smartpay":
      return FileSpreadsheet
    case "design-manager":
      return FileText
    case "hours-report":
      return FileSpreadsheet
  }
}

function getStatusConfig(status: ExportRecord["status"]) {
  switch (status) {
    case "complete":
      return { icon: CheckCircle2, label: "Complete", variant: "default" as const, className: "text-accent" }
    case "pending":
      return { icon: Clock, label: "Pending", variant: "secondary" as const, className: "text-muted-foreground" }
    case "error":
      return { icon: AlertTriangle, label: "Error", variant: "destructive" as const, className: "text-destructive" }
  }
}

export function ExportsContent() {
  const [searchQuery, setSearchQuery] = useState("")
  const [activeTab, setActiveTab] = useState("all")

  const filtered = SAMPLE_EXPORTS.filter((exp) => {
    const matchesSearch =
      !searchQuery ||
      exp.fileName.toLowerCase().includes(searchQuery.toLowerCase()) ||
      exp.payPeriod.includes(searchQuery) ||
      exp.typeLabel.toLowerCase().includes(searchQuery.toLowerCase())

    const matchesTab =
      activeTab === "all" ||
      (activeTab === "smartpay" && exp.type === "smartpay") ||
      (activeTab === "design-manager" && exp.type === "design-manager") ||
      (activeTab === "hours-report" && exp.type === "hours-report")

    return matchesSearch && matchesTab
  })

  const totalExports = SAMPLE_EXPORTS.length
  const completeExports = SAMPLE_EXPORTS.filter((e) => e.status === "complete").length
  const errorExports = SAMPLE_EXPORTS.filter((e) => e.status === "error").length
  const uniquePeriods = new Set(SAMPLE_EXPORTS.map((e) => e.payPeriod)).size

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-foreground">Exports</h1>
        <p className="mt-1 text-muted-foreground">
          View and download SmartPay imports, Design Manager exports, and employee hours reports
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
              <FileSpreadsheet className="h-5 w-5 text-primary" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{totalExports}</p>
              <p className="text-xs text-muted-foreground">Total Exports</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent/10">
              <CheckCircle2 className="h-5 w-5 text-accent" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{completeExports}</p>
              <p className="text-xs text-muted-foreground">Complete</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-destructive/10">
              <AlertTriangle className="h-5 w-5 text-destructive" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{errorExports}</p>
              <p className="text-xs text-muted-foreground">Errors</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
              <Calendar className="h-5 w-5 text-muted-foreground" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{uniquePeriods}</p>
              <p className="text-xs text-muted-foreground">Pay Periods</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="flex flex-col gap-1.5">
        <Label className="text-xs text-muted-foreground">Search</Label>
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search by file name, pay period, or type..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-9"
          />
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="all">All Exports</TabsTrigger>
          <TabsTrigger value="smartpay">SmartPay</TabsTrigger>
          <TabsTrigger value="design-manager">Design Manager</TabsTrigger>
          <TabsTrigger value="hours-report">Hours Report</TabsTrigger>
        </TabsList>

        <TabsContent value={activeTab}>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle className="text-base">Export History</CardTitle>
                <CardDescription>{filtered.length} exports</CardDescription>
              </div>
              <Button variant="outline" size="sm">
                <Download className="mr-2 h-3 w-3" />
                Download All
              </Button>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left">
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">File</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Type</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Pay Period</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Generated</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Size</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Status</th>
                      <th className="pb-3 font-medium text-muted-foreground">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map((exp) => {
                      const Icon = getExportIcon(exp.type)
                      const statusConfig = getStatusConfig(exp.status)
                      const StatusIcon = statusConfig.icon
                      return (
                        <tr key={exp.id} className="border-b last:border-0">
                          <td className="py-3 pr-4">
                            <div className="flex items-center gap-3">
                              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded bg-muted">
                                <Icon className="h-4 w-4 text-muted-foreground" />
                              </div>
                              <span className="font-medium text-foreground">{exp.fileName}</span>
                            </div>
                          </td>
                          <td className="py-3 pr-4">
                            <Badge variant="secondary" className="text-xs">
                              {exp.typeLabel}
                            </Badge>
                          </td>
                          <td className="py-3 pr-4 text-foreground">{exp.payPeriod}</td>
                          <td className="py-3 pr-4 text-foreground">{exp.dateGenerated}</td>
                          <td className="py-3 pr-4 text-muted-foreground">{exp.fileSize}</td>
                          <td className="py-3 pr-4">
                            <div className="flex items-center gap-1.5">
                              <StatusIcon className={`h-3.5 w-3.5 ${statusConfig.className}`} />
                              <span className="text-foreground">{statusConfig.label}</span>
                            </div>
                          </td>
                          <td className="py-3">
                            <div className="flex items-center gap-2">
                              <Button
                                variant="ghost"
                                size="sm"
                                disabled={exp.status !== "complete"}
                                className="h-7 px-2 text-xs"
                              >
                                <Download className="mr-1 h-3 w-3" />
                                Download
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                disabled={exp.status !== "complete"}
                                className="h-7 px-2 text-xs"
                              >
                                <ExternalLink className="mr-1 h-3 w-3" />
                                View
                              </Button>
                            </div>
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
