"use client"

import { useState, useMemo } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Separator } from "@/components/ui/separator"
import {
  Search,
  Download,
  Clock,
  Users,
  TrendingUp,
  AlertTriangle,
  Loader2,
  RefreshCw,
} from "lucide-react"

interface TimesheetEntry {
  employeeNumber: string
  name: string
  dateWorked: string
  hours: number
  jobPunched: string
  jobDescription: string
  inNote: string
  outNote: string
  taskPunch: string
  nonBillable: boolean
}

interface EmployeeHoursReport {
  name: string
  employeeNumber: string
  totalHours: number
  billableHours: number
  nonBillableHours: number
  billablePercent: number
  lunchBreak: number
}

// Sample data matching the Fingercheck API format
const SAMPLE_TIMESHEET: TimesheetEntry[] = [
  { employeeNumber: "1", name: "Aliza Doe", dateWorked: "02/03/2026", hours: 7.5, jobPunched: "1001", jobDescription: "Smith Residence", inNote: "Design consultation", outNote: "", taskPunch: "00", nonBillable: false },
  { employeeNumber: "1", name: "Aliza Doe", dateWorked: "02/04/2026", hours: 8.0, jobPunched: "1002", jobDescription: "Johnson Office", inNote: "Space planning", outNote: "", taskPunch: "00", nonBillable: false },
  { employeeNumber: "1", name: "Aliza Doe", dateWorked: "02/04/2026", hours: 0.5, jobPunched: "1243", jobDescription: "Lunch Break", inNote: "", outNote: "", taskPunch: "", nonBillable: true },
  { employeeNumber: "2", name: "Beth Smith", dateWorked: "02/03/2026", hours: 6.0, jobPunched: "1001", jobDescription: "Smith Residence", inNote: "Material selection", outNote: "", taskPunch: "01", nonBillable: false },
  { employeeNumber: "2", name: "Beth Smith", dateWorked: "02/04/2026", hours: 7.0, jobPunched: "1003", jobDescription: "Park Avenue Condo", inNote: "Design Service", outNote: "", taskPunch: "00", nonBillable: false },
  { employeeNumber: "3", name: "Carol Jones", dateWorked: "02/03/2026", hours: 8.0, jobPunched: "1002", jobDescription: "Johnson Office", inNote: "CAD drawings", outNote: "", taskPunch: "00", nonBillable: false },
  { employeeNumber: "3", name: "Carol Jones", dateWorked: "02/04/2026", hours: 8.0, jobPunched: "1002", jobDescription: "Johnson Office", inNote: "Rendering revisions", outNote: "", taskPunch: "01", nonBillable: false },
  { employeeNumber: "4", name: "Diana Miller", dateWorked: "02/03/2026", hours: 5.5, jobPunched: "1004", jobDescription: "Thompson Estate", inNote: "Design Service", outNote: "", taskPunch: "00", nonBillable: false },
  { employeeNumber: "4", name: "Diana Miller", dateWorked: "02/04/2026", hours: 4.0, jobPunched: "1243", jobDescription: "Holiday Pay", inNote: "", outNote: "", taskPunch: "", nonBillable: true },
]

const SAMPLE_REPORT: EmployeeHoursReport[] = [
  { name: "Aliza Doe", employeeNumber: "1", totalHours: 76.5, billableHours: 69.0, nonBillableHours: 7.5, billablePercent: 0.902, lunchBreak: 3.5 },
  { name: "Beth Smith", employeeNumber: "2", totalHours: 72.0, billableHours: 66.0, nonBillableHours: 6.0, billablePercent: 0.917, lunchBreak: 3.5 },
  { name: "Carol Jones", employeeNumber: "3", totalHours: 80.0, billableHours: 72.0, nonBillableHours: 8.0, billablePercent: 0.9, lunchBreak: 3.5 },
  { name: "Diana Miller", employeeNumber: "4", totalHours: 68.0, billableHours: 55.5, nonBillableHours: 12.5, billablePercent: 0.816, lunchBreak: 3.5 },
]

export function TimesheetViewer() {
  const [searchQuery, setSearchQuery] = useState("")
  const [loading, setLoading] = useState(false)
  const [startDate, setStartDate] = useState("")
  const [endDate, setEndDate] = useState("")

  const filteredTimesheet = useMemo(() => {
    if (!searchQuery) return SAMPLE_TIMESHEET
    const q = searchQuery.toLowerCase()
    return SAMPLE_TIMESHEET.filter(
      (entry) =>
        entry.name.toLowerCase().includes(q) ||
        entry.jobDescription.toLowerCase().includes(q) ||
        entry.jobPunched.includes(q)
    )
  }, [searchQuery])

  const filteredReport = useMemo(() => {
    if (!searchQuery) return SAMPLE_REPORT
    const q = searchQuery.toLowerCase()
    return SAMPLE_REPORT.filter((entry) => entry.name.toLowerCase().includes(q))
  }, [searchQuery])

  const totalHours = SAMPLE_TIMESHEET.reduce((acc, entry) => acc + entry.hours, 0)
  const uniqueEmployees = new Set(SAMPLE_TIMESHEET.map((e) => e.employeeNumber)).size
  const avgBillable = SAMPLE_REPORT.reduce((acc, e) => acc + e.billablePercent, 0) / SAMPLE_REPORT.length

  const handleFetch = () => {
    setLoading(true)
    setTimeout(() => setLoading(false), 1500)
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-foreground">Timesheets</h1>
          <p className="mt-1 text-muted-foreground">View and analyze employee timesheet data from Fingercheck</p>
        </div>
        <Button variant="outline" onClick={handleFetch} disabled={loading}>
          {loading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <RefreshCw className="mr-2 h-4 w-4" />}
          Fetch from API
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
              <Clock className="h-5 w-5 text-primary" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{totalHours.toFixed(1)}</p>
              <p className="text-xs text-muted-foreground">Total Hours</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
              <Users className="h-5 w-5 text-primary" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{uniqueEmployees}</p>
              <p className="text-xs text-muted-foreground">Employees</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent/10">
              <TrendingUp className="h-5 w-5 text-accent" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{(avgBillable * 100).toFixed(0)}%</p>
              <p className="text-xs text-muted-foreground">Avg Billable</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-4 p-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
              <AlertTriangle className="h-5 w-5 text-muted-foreground" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{SAMPLE_TIMESHEET.filter((e) => e.nonBillable).length}</p>
              <p className="text-xs text-muted-foreground">Non-Billable Entries</p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Date Filter and Search */}
      <div className="flex flex-wrap items-end gap-4">
        <div className="flex flex-col gap-1.5">
          <Label className="text-xs text-muted-foreground">Start Date</Label>
          <Input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="w-40" />
        </div>
        <div className="flex flex-col gap-1.5">
          <Label className="text-xs text-muted-foreground">End Date</Label>
          <Input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className="w-40" />
        </div>
        <div className="flex flex-1 flex-col gap-1.5">
          <Label className="text-xs text-muted-foreground">Search</Label>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search by name, job, or code..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9"
            />
          </div>
        </div>
      </div>

      <Tabs defaultValue="raw">
        <TabsList>
          <TabsTrigger value="raw">Raw Timesheet</TabsTrigger>
          <TabsTrigger value="report">Employee Hours Report</TabsTrigger>
        </TabsList>

        <TabsContent value="raw">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle className="text-base">Timesheet Entries</CardTitle>
                <CardDescription>{filteredTimesheet.length} entries</CardDescription>
              </div>
              <Button variant="outline" size="sm">
                <Download className="mr-2 h-3 w-3" />
                Export CSV
              </Button>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left">
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Employee</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Date</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Hours</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Job Code</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Job Description</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Note</th>
                      <th className="pb-3 font-medium text-muted-foreground">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredTimesheet.map((entry, i) => (
                      <tr key={i} className="border-b last:border-0">
                        <td className="py-3 pr-4 font-medium text-foreground">{entry.name}</td>
                        <td className="py-3 pr-4 text-foreground">{entry.dateWorked}</td>
                        <td className="py-3 pr-4 text-foreground">{entry.hours.toFixed(2)}</td>
                        <td className="py-3 pr-4 font-mono text-foreground">{entry.jobPunched}</td>
                        <td className="py-3 pr-4 text-foreground">{entry.jobDescription}</td>
                        <td className="py-3 pr-4 text-muted-foreground">{entry.inNote || "-"}</td>
                        <td className="py-3">
                          <Badge variant={entry.nonBillable ? "secondary" : "default"} className="text-xs">
                            {entry.nonBillable ? "Non-Billable" : "Billable"}
                          </Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="report">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle className="text-base">Employee Hours Report</CardTitle>
                <CardDescription>Billable hours and productivity breakdown</CardDescription>
              </div>
              <Button variant="outline" size="sm">
                <Download className="mr-2 h-3 w-3" />
                Export Excel
              </Button>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left">
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Employee</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Total Hours</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Billable</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Non-Billable</th>
                      <th className="pb-3 pr-4 font-medium text-muted-foreground">Billable %</th>
                      <th className="pb-3 font-medium text-muted-foreground">Lunch Break</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredReport.map((entry, i) => (
                      <tr key={i} className="border-b last:border-0">
                        <td className="py-3 pr-4 font-medium text-foreground">{entry.name}</td>
                        <td className="py-3 pr-4 text-foreground">{entry.totalHours.toFixed(2)}</td>
                        <td className="py-3 pr-4 text-foreground">{entry.billableHours.toFixed(2)}</td>
                        <td className="py-3 pr-4 text-foreground">{entry.nonBillableHours.toFixed(2)}</td>
                        <td className="py-3 pr-4">
                          <div className="flex items-center gap-2">
                            <div className="h-2 w-16 overflow-hidden rounded-full bg-muted">
                              <div
                                className="h-full rounded-full bg-accent"
                                style={{ width: `${entry.billablePercent * 100}%` }}
                              />
                            </div>
                            <span className="text-foreground">{(entry.billablePercent * 100).toFixed(0)}%</span>
                          </div>
                        </td>
                        <td className="py-3 text-foreground">{entry.lunchBreak.toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr className="border-t-2 font-semibold">
                      <td className="py-3 pr-4 text-foreground">Total</td>
                      <td className="py-3 pr-4 text-foreground">{filteredReport.reduce((a, e) => a + e.totalHours, 0).toFixed(2)}</td>
                      <td className="py-3 pr-4 text-foreground">{filteredReport.reduce((a, e) => a + e.billableHours, 0).toFixed(2)}</td>
                      <td className="py-3 pr-4 text-foreground">{filteredReport.reduce((a, e) => a + e.nonBillableHours, 0).toFixed(2)}</td>
                      <td className="py-3 pr-4 text-foreground">{(avgBillable * 100).toFixed(0)}%</td>
                      <td className="py-3 text-foreground">{filteredReport.reduce((a, e) => a + e.lunchBreak, 0).toFixed(2)}</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
