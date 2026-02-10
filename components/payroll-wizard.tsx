"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Checkbox } from "@/components/ui/checkbox"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Progress } from "@/components/ui/progress"
import { Separator } from "@/components/ui/separator"
import { toast } from "sonner"
import {
  CheckCircle2,
  Circle,
  Upload,
  CalendarDays,
  AlertTriangle,
  Loader2,
  ArrowLeft,
  ArrowRight,
  FileSpreadsheet,
  Check,
} from "lucide-react"

const STEPS = [
  { id: "checklist", label: "Checklist" },
  { id: "dates", label: "Date Range" },
  { id: "files", label: "Upload Files" },
  { id: "process", label: "Process" },
  { id: "review", label: "Review" },
]

const CHECKLIST_ITEMS = [
  { id: "pto", label: "Approved all PTO requests in Monday.com" },
  { id: "reimb", label: "Approved all Reimbursement requests in Monday.com" },
  { id: "employees", label: "Added any new employees (if applicable)" },
  { id: "rendering", label: "Rendering spreadsheet in Monday is up to date" },
]

const REQUIRED_FILES = [
  { id: "lumpsum", label: "LumpSum.csv", description: "Lump sum payment data" },
  { id: "doublerate", label: "DoubleRateEmployees.csv", description: "Employees with two pay rates" },
  { id: "comments", label: "JobsRequiringComments.csv", description: "Jobs that require comments in Design Manager" },
  { id: "deductions", label: "DesignerTimeToDeduct.csv", description: "Designer time deductions" },
  { id: "hoursjournal", label: "Hours Journal (Excel)", description: "Hours Journal - Susan Strauss Hours Journal" },
  { id: "employees", label: "Employees File (Excel)", description: "Employees / Managers / Salespeople" },
]

export function PayrollWizard() {
  const [currentStep, setCurrentStep] = useState(0)
  const [checkedItems, setCheckedItems] = useState<Record<string, boolean>>({})
  const [startDate, setStartDate] = useState("")
  const [endDate, setEndDate] = useState("")
  const [uploadedFiles, setUploadedFiles] = useState<Record<string, File>>({})
  const [processing, setProcessing] = useState(false)
  const [processLog, setProcessLog] = useState<string[]>([])
  const [processComplete, setProcessComplete] = useState(false)

  const allChecked = CHECKLIST_ITEMS.every((item) => checkedItems[item.id])
  const allFilesUploaded = REQUIRED_FILES.every((file) => uploadedFiles[file.id])

  const validateDates = () => {
    if (!startDate || !endDate) return false
    const start = new Date(startDate)
    const end = new Date(endDate)
    const diffDays = Math.round((end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24)) + 1
    return diffDays === 14
  }

  const handleFileUpload = (fileId: string, file: File | null) => {
    if (file) {
      setUploadedFiles((prev) => ({ ...prev, [fileId]: file }))
    }
  }

  const handleProcess = async () => {
    setProcessing(true)
    setProcessLog([])

    const steps = [
      "Fetching timesheet data from Fingercheck API...",
      "Loading employee info from Google Sheets...",
      "Updating rendering package from Monday.com...",
      "Processing timesheet entries...",
      "Generating client designer rates...",
      "Creating Design Manager export...",
      "Calculating hourly employee overtime...",
      "Calculating designer pay...",
      "Creating SmartPay export...",
      "Fetching approved PTO requests...",
      "Fetching reimbursements from Monday.com...",
      "Generating employee hours report...",
      "Validating SmartPay against Hours Journal...",
      "Processing complete!",
    ]

    for (const step of steps) {
      await new Promise((resolve) => setTimeout(resolve, 800))
      setProcessLog((prev) => [...prev, step])
    }

    setProcessing(false)
    setProcessComplete(true)
    toast.success("Payroll processing complete!")
  }

  const canProceed = () => {
    switch (currentStep) {
      case 0:
        return allChecked
      case 1:
        return validateDates()
      case 2:
        return allFilesUploaded
      case 3:
        return processComplete
      default:
        return true
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-foreground">Run Payroll</h1>
        <p className="mt-1 text-muted-foreground">Process payroll for the current pay period</p>
      </div>

      {/* Step Indicator */}
      <div className="flex items-center gap-2">
        {STEPS.map((step, index) => (
          <div key={step.id} className="flex items-center gap-2">
            <button
              onClick={() => index < currentStep && setCurrentStep(index)}
              className="flex items-center gap-2 disabled:cursor-default"
              disabled={index > currentStep}
            >
              <div className={`flex h-8 w-8 items-center justify-center rounded-full text-sm font-semibold transition-colors ${
                index < currentStep
                  ? "bg-accent text-accent-foreground"
                  : index === currentStep
                  ? "bg-primary text-primary-foreground"
                  : "bg-muted text-muted-foreground"
              }`}>
                {index < currentStep ? <Check className="h-4 w-4" /> : index + 1}
              </div>
              <span className={`hidden text-sm font-medium md:block ${
                index === currentStep ? "text-foreground" : "text-muted-foreground"
              }`}>
                {step.label}
              </span>
            </button>
            {index < STEPS.length - 1 && (
              <div className={`hidden h-[2px] w-8 md:block ${
                index < currentStep ? "bg-accent" : "bg-border"
              }`} />
            )}
          </div>
        ))}
      </div>

      <Progress value={((currentStep + 1) / STEPS.length) * 100} className="h-1" />

      {/* Step Content */}
      {currentStep === 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Pre-Run Checklist</CardTitle>
            <CardDescription>Confirm you have completed the following items before running payroll</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col gap-4">
              {CHECKLIST_ITEMS.map((item) => (
                <label key={item.id} className="flex cursor-pointer items-center gap-3 rounded-lg border p-4 transition-colors hover:bg-muted/50">
                  <Checkbox
                    checked={checkedItems[item.id] || false}
                    onCheckedChange={(checked) =>
                      setCheckedItems((prev) => ({ ...prev, [item.id]: checked === true }))
                    }
                  />
                  <span className="text-sm font-medium text-foreground">{item.label}</span>
                </label>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {currentStep === 1 && (
        <Card>
          <CardHeader>
            <CardTitle>Select Pay Period</CardTitle>
            <CardDescription>Enter the start and end dates for the pay period (must be exactly 14 days)</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col gap-6">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="flex flex-col gap-2">
                  <Label htmlFor="start-date">Start Date</Label>
                  <Input
                    id="start-date"
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                  />
                </div>
                <div className="flex flex-col gap-2">
                  <Label htmlFor="end-date">End Date</Label>
                  <Input
                    id="end-date"
                    type="date"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                  />
                </div>
              </div>

              {startDate && endDate && !validateDates() && (
                <div className="flex items-center gap-2 rounded-md bg-destructive/10 p-3 text-sm text-destructive">
                  <AlertTriangle className="h-4 w-4" />
                  <span>The date range must be exactly 14 days.</span>
                </div>
              )}

              {startDate && endDate && validateDates() && (
                <div className="flex items-center gap-2 rounded-md bg-accent/10 p-3 text-sm text-accent">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>
                    Pay period: {new Date(startDate + "T12:00:00").toLocaleDateString()} to{" "}
                    {new Date(endDate + "T12:00:00").toLocaleDateString()} (14 days)
                  </span>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {currentStep === 2 && (
        <Card>
          <CardHeader>
            <CardTitle>Upload Input Files</CardTitle>
            <CardDescription>Upload all required files for payroll processing</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col gap-4">
              {REQUIRED_FILES.map((file) => (
                <div key={file.id} className="flex items-center gap-4 rounded-lg border p-4">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
                    {uploadedFiles[file.id] ? (
                      <CheckCircle2 className="h-5 w-5 text-accent" />
                    ) : (
                      <FileSpreadsheet className="h-5 w-5 text-muted-foreground" />
                    )}
                  </div>
                  <div className="flex-1">
                    <p className="text-sm font-medium text-foreground">{file.label}</p>
                    <p className="text-xs text-muted-foreground">{file.description}</p>
                    {uploadedFiles[file.id] && (
                      <p className="mt-1 text-xs text-accent">{uploadedFiles[file.id].name}</p>
                    )}
                  </div>
                  <label className="cursor-pointer">
                    <input
                      type="file"
                      className="hidden"
                      accept={file.label.endsWith(".csv") ? ".csv" : ".xlsx,.xls"}
                      onChange={(e) => handleFileUpload(file.id, e.target.files?.[0] || null)}
                    />
                    <span className="inline-flex items-center gap-1 rounded-md bg-secondary px-3 py-1.5 text-sm font-medium text-secondary-foreground hover:bg-secondary/80">
                      <Upload className="h-3 w-3" />
                      {uploadedFiles[file.id] ? "Replace" : "Upload"}
                    </span>
                  </label>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {currentStep === 3 && (
        <Card>
          <CardHeader>
            <CardTitle>Process Payroll</CardTitle>
            <CardDescription>
              Fetching data from Fingercheck, processing timesheets, and generating exports
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col gap-4">
              {!processing && !processComplete && (
                <div className="flex flex-col items-center gap-4 py-8">
                  <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                    <CalendarDays className="h-8 w-8 text-primary" />
                  </div>
                  <p className="text-center text-muted-foreground">
                    Ready to process payroll for{" "}
                    {new Date(startDate + "T12:00:00").toLocaleDateString()} to{" "}
                    {new Date(endDate + "T12:00:00").toLocaleDateString()}
                  </p>
                  <Button onClick={handleProcess} size="lg">
                    Start Processing
                  </Button>
                </div>
              )}

              {(processing || processComplete) && (
                <div className="rounded-lg bg-muted/50 p-4">
                  <div className="flex flex-col gap-2 font-mono text-sm">
                    {processLog.map((log, i) => (
                      <div key={i} className="flex items-center gap-2">
                        {i === processLog.length - 1 && processing ? (
                          <Loader2 className="h-3 w-3 animate-spin text-primary" />
                        ) : (
                          <CheckCircle2 className="h-3 w-3 text-accent" />
                        )}
                        <span className="text-foreground">{log}</span>
                      </div>
                    ))}
                    {processing && (
                      <div className="flex items-center gap-2">
                        <Loader2 className="h-3 w-3 animate-spin text-primary" />
                        <span className="text-muted-foreground">Working...</span>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {processComplete && (
                <div className="flex items-center gap-2 rounded-md bg-accent/10 p-3 text-sm text-accent">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>All payroll processing steps completed successfully.</span>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {currentStep === 4 && (
        <Card>
          <CardHeader>
            <CardTitle>Review Results</CardTitle>
            <CardDescription>Review the payroll processing results and generated exports</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col gap-4">
              <ResultItem
                title="Design Manager Export"
                description="Monthly timesheet exports for Design Manager import"
                status="success"
              />
              <ResultItem
                title="SmartPay Export"
                description="Timesheet CSV ready for SmartPay import"
                status="success"
              />
              <ResultItem
                title="Employee Hours Report"
                description="Excel report with billable hours, tasks, and SSD profits"
                status="success"
              />
              <ResultItem
                title="Validation"
                description="SmartPay totals verified against Hours Journal"
                status="success"
              />
              <ResultItem
                title="PTO Requests"
                description="Approved PTO entries pulled from Monday.com"
                status="success"
              />
              <ResultItem
                title="Reimbursements"
                description="Reimbursements to be added to payroll from Monday.com"
                status="success"
              />

              <Separator className="my-2" />

              <div className="flex gap-3">
                <Button>
                  Send Emails
                </Button>
                <Button variant="outline">
                  Upload to Google Drive
                </Button>
                <Button variant="outline">
                  Download All Exports
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Navigation Buttons */}
      <div className="flex items-center justify-between">
        <Button
          variant="outline"
          onClick={() => setCurrentStep((prev) => Math.max(0, prev - 1))}
          disabled={currentStep === 0}
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back
        </Button>
        <Button
          onClick={() => setCurrentStep((prev) => Math.min(STEPS.length - 1, prev + 1))}
          disabled={!canProceed() || currentStep === STEPS.length - 1}
        >
          Next
          <ArrowRight className="ml-2 h-4 w-4" />
        </Button>
      </div>
    </div>
  )
}

function ResultItem({ title, description, status }: {
  title: string
  description: string
  status: "success" | "warning" | "error"
}) {
  return (
    <div className="flex items-center gap-4 rounded-lg border p-4">
      <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${
        status === "success" ? "bg-accent/10" : status === "warning" ? "bg-yellow-50" : "bg-destructive/10"
      }`}>
        {status === "success" ? (
          <CheckCircle2 className="h-5 w-5 text-accent" />
        ) : status === "warning" ? (
          <AlertTriangle className="h-5 w-5 text-yellow-600" />
        ) : (
          <Circle className="h-5 w-5 text-destructive" />
        )}
      </div>
      <div className="flex-1">
        <p className="text-sm font-medium text-foreground">{title}</p>
        <p className="text-xs text-muted-foreground">{description}</p>
      </div>
      <Badge variant={status === "success" ? "default" : status === "warning" ? "secondary" : "destructive"}>
        {status === "success" ? "Ready" : status === "warning" ? "Warning" : "Error"}
      </Badge>
    </div>
  )
}
