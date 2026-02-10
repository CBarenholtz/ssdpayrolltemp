"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { PlayCircle, Clock, Users, FileSpreadsheet, CalendarDays, Receipt, ArrowRight } from "lucide-react"
import Link from "next/link"

const quickActions = [
  { label: "Run Payroll", href: "/run-payroll", icon: PlayCircle, description: "Start a new payroll run" },
  { label: "View Timesheets", href: "/timesheets", icon: Clock, description: "Review employee time data" },
  { label: "View Exports", href: "/exports", icon: FileSpreadsheet, description: "SmartPay and Design Manager" },
]

export function DashboardContent() {
  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-foreground">Dashboard</h1>
        <p className="mt-1 text-muted-foreground">
          Susan Strauss Design Payroll Management
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <SummaryCard title="Employees" value="--" description="Active employees" icon={Users} />
        <SummaryCard title="PTO Requests" value="--" description="Pending approval" icon={CalendarDays} />
        <SummaryCard title="Reimbursements" value="--" description="To be added to payroll" icon={Receipt} />
        <SummaryCard title="Last Payroll" value="--" description="Most recent run" icon={FileSpreadsheet} />
      </div>

      <div>
        <h2 className="mb-4 text-lg font-semibold text-foreground">Quick Actions</h2>
        <div className="grid gap-4 md:grid-cols-3">
          {quickActions.map((action) => (
            <Link key={action.href} href={action.href}>
              <Card className="group cursor-pointer transition-all hover:border-primary/30 hover:shadow-md">
                <CardContent className="flex items-center gap-4 p-6">
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-primary/10">
                    <action.icon className="h-6 w-6 text-primary" />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold text-foreground">{action.label}</h3>
                    <p className="text-sm text-muted-foreground">{action.description}</p>
                  </div>
                  <ArrowRight className="h-4 w-4 text-muted-foreground opacity-0 transition-opacity group-hover:opacity-100" />
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Payroll Workflow</CardTitle>
          <CardDescription>Follow these steps each pay period to process payroll</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col gap-4">
            <WorkflowStep step={1} title="Pre-Run Checklist" description="Approve PTO, reimbursements, and update rendering spreadsheet in Monday.com" status="pending" />
            <WorkflowStep step={2} title="Upload Input Files" description="Upload LumpSum.csv, DoubleRateEmployees.csv, Hours Journal, and Employees file" status="pending" />
            <WorkflowStep step={3} title="Fetch Timesheet Data" description="Pull timesheet data from Fingercheck API for the selected date range" status="pending" />
            <WorkflowStep step={4} title="Generate Exports" description="Create SmartPay import, Design Manager imports, and employee hours report" status="pending" />
            <WorkflowStep step={5} title="Review and Send" description="Review validation results, send exports via email, and upload to Google Drive" status="pending" />
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function SummaryCard({ title, value, description, icon: Icon }: {
  title: string
  value: string
  description: string
  icon: React.ComponentType<{ className?: string }>
}) {
  return (
    <Card>
      <CardContent className="flex items-center gap-4 p-6">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
          <Icon className="h-5 w-5 text-muted-foreground" />
        </div>
        <div>
          <p className="text-2xl font-bold text-foreground">{value}</p>
          <p className="text-sm text-muted-foreground">{description}</p>
        </div>
      </CardContent>
    </Card>
  )
}

function WorkflowStep({ step, title, description, status }: {
  step: number
  title: string
  description: string
  status: "pending" | "in-progress" | "complete"
}) {
  return (
    <div className="flex items-start gap-4">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-muted text-sm font-semibold text-muted-foreground">
        {step}
      </div>
      <div className="flex-1">
        <div className="flex items-center gap-2">
          <h4 className="font-medium text-foreground">{title}</h4>
          <Badge variant="secondary" className="text-xs">
            {status === "complete" ? "Done" : status === "in-progress" ? "In Progress" : "Pending"}
          </Badge>
        </div>
        <p className="mt-0.5 text-sm text-muted-foreground">{description}</p>
      </div>
    </div>
  )
}
