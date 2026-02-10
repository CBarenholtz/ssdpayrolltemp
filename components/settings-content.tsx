"use client"

import React from "react"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Switch } from "@/components/ui/switch"
import { Separator } from "@/components/ui/separator"
import { Badge } from "@/components/ui/badge"
import { toast } from "sonner"
import {
  Settings,
  Key,
  Mail,
  Globe,
  Database,
  CheckCircle2,
  AlertTriangle,
  Save,
} from "lucide-react"

interface IntegrationStatus {
  name: string
  description: string
  connected: boolean
  icon: React.ComponentType<{ className?: string }>
  lastSync: string | null
}

const INTEGRATIONS: IntegrationStatus[] = [
  { name: "Fingercheck API", description: "Employee timesheet and payroll data", connected: true, icon: Database, lastSync: "02/09/2026 3:45 PM" },
  { name: "Monday.com", description: "PTO requests, reimbursements, and rendering data", connected: true, icon: Globe, lastSync: "02/09/2026 2:30 PM" },
  { name: "Google Sheets", description: "Employee info and design manager data", connected: true, icon: Database, lastSync: "02/08/2026 5:00 PM" },
  { name: "Google Drive", description: "Export file storage and sharing", connected: false, icon: Database, lastSync: null },
  { name: "SmartPay", description: "Payroll processing system", connected: true, icon: Database, lastSync: "02/03/2026 10:15 AM" },
]

export function SettingsContent() {
  const [companyName, setCompanyName] = useState("Susan Strauss Design")
  const [adminEmail, setAdminEmail] = useState("cbarenholtz@proactovate.com")
  const [payPeriodDays, setPayPeriodDays] = useState("14")
  const [emailNotifications, setEmailNotifications] = useState(true)
  const [autoFetch, setAutoFetch] = useState(false)
  const [autoValidate, setAutoValidate] = useState(true)
  const [fingercheckKey, setFingercheckKey] = useState("")
  const [mondayKey, setMondayKey] = useState("")

  const handleSave = () => {
    toast.success("Settings saved successfully!")
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-foreground">Settings</h1>
        <p className="mt-1 text-muted-foreground">
          Configure payroll system preferences and integrations
        </p>
      </div>

      {/* General Settings */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
              <Settings className="h-5 w-5 text-primary" />
            </div>
            <div>
              <CardTitle className="text-base">General</CardTitle>
              <CardDescription>Basic company and payroll settings</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col gap-6">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-2">
                <Label htmlFor="company-name">Company Name</Label>
                <Input
                  id="company-name"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                />
              </div>
              <div className="flex flex-col gap-2">
                <Label htmlFor="admin-email">Admin Email</Label>
                <Input
                  id="admin-email"
                  type="email"
                  value={adminEmail}
                  onChange={(e) => setAdminEmail(e.target.value)}
                />
              </div>
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-2">
                <Label htmlFor="pay-period">Pay Period Length (days)</Label>
                <Input
                  id="pay-period"
                  type="number"
                  value={payPeriodDays}
                  onChange={(e) => setPayPeriodDays(e.target.value)}
                />
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Notifications */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
              <Mail className="h-5 w-5 text-primary" />
            </div>
            <div>
              <CardTitle className="text-base">Notifications</CardTitle>
              <CardDescription>Email alerts and notification preferences</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col gap-4">
            <div className="flex items-center justify-between rounded-lg border p-4">
              <div>
                <p className="text-sm font-medium text-foreground">Email Notifications</p>
                <p className="text-xs text-muted-foreground">Receive email alerts for payroll events and approvals</p>
              </div>
              <Switch checked={emailNotifications} onCheckedChange={setEmailNotifications} />
            </div>
            <div className="flex items-center justify-between rounded-lg border p-4">
              <div>
                <p className="text-sm font-medium text-foreground">Auto-Fetch Timesheets</p>
                <p className="text-xs text-muted-foreground">Automatically pull timesheet data on payroll day</p>
              </div>
              <Switch checked={autoFetch} onCheckedChange={setAutoFetch} />
            </div>
            <div className="flex items-center justify-between rounded-lg border p-4">
              <div>
                <p className="text-sm font-medium text-foreground">Auto-Validate Exports</p>
                <p className="text-xs text-muted-foreground">Automatically validate SmartPay totals against Hours Journal</p>
              </div>
              <Switch checked={autoValidate} onCheckedChange={setAutoValidate} />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* API Keys */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
              <Key className="h-5 w-5 text-primary" />
            </div>
            <div>
              <CardTitle className="text-base">API Keys</CardTitle>
              <CardDescription>Manage API credentials for third-party integrations</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col gap-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="fingercheck-key">Fingercheck API Key</Label>
              <Input
                id="fingercheck-key"
                type="password"
                placeholder="Enter your Fingercheck API key"
                value={fingercheckKey}
                onChange={(e) => setFingercheckKey(e.target.value)}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="monday-key">Monday.com API Key</Label>
              <Input
                id="monday-key"
                type="password"
                placeholder="Enter your Monday.com API key"
                value={mondayKey}
                onChange={(e) => setMondayKey(e.target.value)}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Integrations */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
              <Globe className="h-5 w-5 text-primary" />
            </div>
            <div>
              <CardTitle className="text-base">Integrations</CardTitle>
              <CardDescription>Connected services and sync status</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col gap-3">
            {INTEGRATIONS.map((integration) => {
              const Icon = integration.icon
              return (
                <div key={integration.name} className="flex items-center gap-4 rounded-lg border p-4">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted">
                    <Icon className="h-5 w-5 text-muted-foreground" />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <h4 className="text-sm font-medium text-foreground">{integration.name}</h4>
                      <Badge variant={integration.connected ? "default" : "secondary"} className="text-xs">
                        {integration.connected ? "Connected" : "Not Connected"}
                      </Badge>
                    </div>
                    <p className="text-xs text-muted-foreground">{integration.description}</p>
                    {integration.lastSync && (
                      <p className="mt-0.5 text-xs text-muted-foreground">
                        Last sync: {integration.lastSync}
                      </p>
                    )}
                  </div>
                  <div className="shrink-0">
                    {integration.connected ? (
                      <CheckCircle2 className="h-5 w-5 text-accent" />
                    ) : (
                      <AlertTriangle className="h-5 w-5 text-muted-foreground" />
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        </CardContent>
      </Card>

      <div className="flex justify-end">
        <Button onClick={handleSave}>
          <Save className="mr-2 h-4 w-4" />
          Save Settings
        </Button>
      </div>
    </div>
  )
}
