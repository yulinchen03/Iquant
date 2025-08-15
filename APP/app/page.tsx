"use client"

import { useState } from "react"
import {
  Sidebar,
  SidebarContent,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
  SidebarTrigger,
  SidebarInset,
  useSidebar,
} from "@/components/ui/sidebar"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Calendar } from "@/components/ui/calendar"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { toast } from "@/hooks/use-toast"
import { BarChart3, TrendingUp, CalendarIcon, FileText, Download, X } from "lucide-react"
import { format } from "date-fns"
import { cn } from "@/lib/utils"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"

// Mock data for portfolio value over time
const portfolioData = [
  { date: "2024-01", value: 45000 },
  { date: "2024-02", value: 47500 },
  { date: "2024-03", value: 44200 },
  { date: "2024-04", value: 48900 },
  { date: "2024-05", value: 52300 },
  { date: "2024-06", value: 49800 },
  { date: "2024-07", value: 53600 },
  { date: "2024-08", value: 51200 },
  { date: "2024-09", value: 55800 },
  { date: "2024-10", value: 58400 },
  { date: "2024-11", value: 61200 },
  { date: "2024-12", value: 64750 },
]

// Mock trading plans data
const mockTradingPlans = {
  "2024-12-10": [
    { ticker: "NVDA", pdfFile: "nvda-analysis-dec-2024.pdf" },
    { ticker: "AAPL", pdfFile: "aapl-analysis-dec-2024.pdf" },
    { ticker: "TSLA", pdfFile: "tsla-analysis-dec-2024.pdf" },
  ],
  "2024-12-09": [
    { ticker: "MSFT", pdfFile: "msft-analysis-dec-2024.pdf" },
    { ticker: "GOOGL", pdfFile: "googl-analysis-dec-2024.pdf" },
  ],
  "2024-12-08": [
    { ticker: "AMD", pdfFile: "amd-analysis-dec-2024.pdf" },
    { ticker: "META", pdfFile: "meta-analysis-dec-2024.pdf" },
    { ticker: "AMZN", pdfFile: "amzn-analysis-dec-2024.pdf" },
  ],
}

interface AppSidebarProps {
  activeTab: string
  setActiveTab: (tab: string) => void
}

function AppSidebar({ activeTab, setActiveTab }: AppSidebarProps) {
  const { setOpen } = useSidebar()

  return (
    <Sidebar className="bg-black border-r border-gray-800">
      <SidebarHeader className="border-b border-gray-800 bg-black">
        <div className="flex items-center justify-between px-4 py-2">
          <div className="flex items-center gap-2">
            <BarChart3 className="h-6 w-6 text-green-400" />
            <span className="font-semibold text-lg text-white">Portfolio Tracker</span>
          </div>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setOpen(false)}
            className="h-8 w-8 text-gray-400 hover:text-white hover:bg-gray-800"
          >
            <X className="h-4 w-4" />
            <span className="sr-only">Close sidebar</span>
          </Button>
        </div>
      </SidebarHeader>
      <SidebarContent className="bg-black">
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton
              onClick={() => setActiveTab("portfolio")}
              className={cn(
                "text-gray-300 hover:text-white hover:bg-gray-800 data-[active=true]:bg-green-400/10 data-[active=true]:text-green-400",
                activeTab === "portfolio" && "bg-green-400/10 text-green-400 border-r-2 border-green-400",
              )}
              isActive={activeTab === "portfolio"}
            >
              <TrendingUp className="h-4 w-4" />
              <span>Portfolio Overview</span>
            </SidebarMenuButton>
          </SidebarMenuItem>
          <SidebarMenuItem>
            <SidebarMenuButton
              onClick={() => setActiveTab("plans")}
              className={cn(
                "text-gray-300 hover:text-white hover:bg-gray-800 data-[active=true]:bg-green-400/10 data-[active=true]:text-green-400",
                activeTab === "plans" && "bg-green-400/10 text-green-400 border-r-2 border-green-400",
              )}
              isActive={activeTab === "plans"}
            >
              <FileText className="h-4 w-4" />
              <span>Trading Plans</span>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarContent>
    </Sidebar>
  )
}

export default function Dashboard() {
  const [selectedDate, setSelectedDate] = useState<Date>(new Date())
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [portfolioStatus, setPortfolioStatus] = useState<"ACTIVE" | "INACTIVE">("ACTIVE")
  const [currentValue, setCurrentValue] = useState(64750)
  const [activeTab, setActiveTab] = useState("portfolio")

  // Mock API calls
  const fetchPortfolioData = async () => {
    // Mock /portfolio GET endpoint
    return {
      status: portfolioStatus,
      portfolio_value: currentValue,
    }
  }

  const runAnalysis = async () => {
    setIsAnalyzing(true)
    try {
      // Mock /analysis GET endpoint
      await new Promise((resolve) => setTimeout(resolve, 2000)) // Simulate API call
      toast({
        title: "Analysis Complete",
        description: "Trading plans have been updated successfully.",
      })
    } catch (error) {
      toast({
        title: "Analysis Failed",
        description: "Error: Unable to complete analysis. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsAnalyzing(false)
    }
  }

  const fetchTradingPlans = async (date: Date) => {
    // Mock /plans GET endpoint
    const dateKey = format(date, "yyyy-MM-dd")
    return mockTradingPlans[dateKey as keyof typeof mockTradingPlans] || []
  }

  const selectedDateKey = format(selectedDate, "yyyy-MM-dd")
  const tradingPlans = mockTradingPlans[selectedDateKey as keyof typeof mockTradingPlans] || []

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value)
  }

  const calculateChange = () => {
    const previousValue = portfolioData[portfolioData.length - 2]?.value || 0
    const change = currentValue - previousValue
    const changePercent = ((change / previousValue) * 100).toFixed(2)
    return { change, changePercent }
  }

  const { change, changePercent } = calculateChange()

  return (
    <div className="min-h-screen bg-black text-white">
      <SidebarProvider defaultOpen={false} className="dark">
        <AppSidebar activeTab={activeTab} setActiveTab={setActiveTab} />
        <SidebarInset>
          <header className="flex h-16 items-center gap-4 border-b border-gray-800 bg-black px-6">
            <SidebarTrigger className="text-gray-400 hover:text-white" />
            <h1 className="text-xl font-semibold text-white">Portfolio Dashboard</h1>
          </header>

          <main className="flex-1 p-6 bg-black">
            <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
              <TabsList className="bg-gray-900 border border-gray-800">
                <TabsTrigger
                  value="portfolio"
                  className="data-[state=active]:bg-green-400 data-[state=active]:text-black"
                >
                  Portfolio Overview
                </TabsTrigger>
                <TabsTrigger value="plans" className="data-[state=active]:bg-green-400 data-[state=active]:text-black">
                  Trading Plans
                </TabsTrigger>
              </TabsList>

              <TabsContent value="portfolio" className="space-y-6">
                {/* Portfolio Status and Value */}
                <div className="grid gap-6 md:grid-cols-3">
                  <Card className="bg-gray-900 border-gray-800">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                      <CardTitle className="text-sm font-medium text-gray-300">Portfolio Status</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <Badge
                        variant={portfolioStatus === "ACTIVE" ? "default" : "secondary"}
                        className={
                          portfolioStatus === "ACTIVE" ? "bg-green-400 text-black" : "bg-gray-700 text-gray-300"
                        }
                      >
                        {portfolioStatus}
                      </Badge>
                    </CardContent>
                  </Card>

                  <Card className="bg-gray-900 border-gray-800">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                      <CardTitle className="text-sm font-medium text-gray-300">Current Value</CardTitle>
                      <TrendingUp className="h-4 w-4 text-green-400" />
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold text-white">{formatCurrency(currentValue)}</div>
                    </CardContent>
                  </Card>

                  <Card className="bg-gray-900 border-gray-800">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                      <CardTitle className="text-sm font-medium text-gray-300">Monthly Change</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold text-white">{formatCurrency(change)}</div>
                      <p className={cn("text-xs", change >= 0 ? "text-green-400" : "text-red-400")}>
                        {change >= 0 ? "+" : ""}
                        {changePercent}% from last month
                      </p>
                    </CardContent>
                  </Card>
                </div>

                {/* Portfolio Chart */}
                <Card className="bg-gray-900 border-gray-800">
                  <CardHeader>
                    <CardTitle className="text-white">Portfolio Value Over Time</CardTitle>
                    <CardDescription className="text-gray-400">
                      Track your portfolio performance over the past year
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="h-[400px]">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={portfolioData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                          <XAxis dataKey="date" stroke="#9CA3AF" />
                          <YAxis tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`} stroke="#9CA3AF" />
                          <Tooltip
                            formatter={(value) => [formatCurrency(value as number), "Portfolio Value"]}
                            labelFormatter={(label) => `Month: ${label}`}
                            contentStyle={{
                              backgroundColor: "#1F2937",
                              border: "1px solid #374151",
                              borderRadius: "8px",
                              color: "#F3F4F6",
                            }}
                          />
                          <Line
                            type="monotone"
                            dataKey="value"
                            stroke="#4ADE80"
                            strokeWidth={3}
                            dot={{ fill: "#4ADE80", strokeWidth: 2, r: 4 }}
                            activeDot={{ r: 6, fill: "#4ADE80" }}
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>

                {/* Analysis Button */}
                <Card className="bg-gray-900 border-gray-800">
                  <CardHeader>
                    <CardTitle className="text-white">Portfolio Analysis</CardTitle>
                    <CardDescription className="text-gray-400">
                      Run analysis to update your current trading plans
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <Button
                      onClick={runAnalysis}
                      disabled={isAnalyzing}
                      className="w-full md:w-auto bg-green-400 hover:bg-green-500 text-black font-semibold"
                    >
                      {isAnalyzing ? "Running Analysis..." : "Run Analysis"}
                    </Button>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="plans" className="space-y-6">
                {/* Date Picker */}
                <Card className="bg-gray-900 border-gray-800">
                  <CardHeader>
                    <CardTitle className="text-white">Trading Plans</CardTitle>
                    <CardDescription className="text-gray-400">Select a date to view trading plans</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <Popover>
                      <PopoverTrigger asChild>
                        <Button
                          variant="outline"
                          className={cn(
                            "w-[280px] justify-start text-left font-normal bg-gray-800 border-gray-700 text-white hover:bg-gray-700",
                            !selectedDate && "text-gray-400",
                          )}
                        >
                          <CalendarIcon className="mr-2 h-4 w-4 text-green-400" />
                          {selectedDate ? format(selectedDate, "PPP") : <span>Pick a date</span>}
                        </Button>
                      </PopoverTrigger>
                      <PopoverContent className="w-auto p-0 bg-gray-900 border-gray-700">
                        <Calendar
                          mode="single"
                          selected={selectedDate}
                          onSelect={(date) => date && setSelectedDate(date)}
                          initialFocus
                          className="bg-gray-900 text-white"
                        />
                      </PopoverContent>
                    </Popover>
                  </CardContent>
                </Card>

                {/* Trading Plans List */}
                <Card className="bg-gray-900 border-gray-800">
                  <CardHeader>
                    <CardTitle className="text-white">Plans for {format(selectedDate, "MMMM d, yyyy")}</CardTitle>
                    <CardDescription className="text-gray-400">
                      {tradingPlans.length} trading plan{tradingPlans.length !== 1 ? "s" : ""} available
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    {tradingPlans.length > 0 ? (
                      <div className="space-y-4">
                        {tradingPlans.map((plan, index) => (
                          <div
                            key={index}
                            className="flex items-center justify-between p-4 border border-gray-700 rounded-lg bg-gray-800/50 hover:bg-gray-800 transition-colors"
                          >
                            <div className="flex items-center gap-3">
                              <FileText className="h-5 w-5 text-green-400" />
                              <div>
                                <p className="font-medium text-white">{plan.ticker}</p>
                                <p className="text-sm text-gray-400">{plan.pdfFile}</p>
                              </div>
                            </div>
                            <Button
                              variant="outline"
                              size="sm"
                              className="bg-green-400 hover:bg-green-500 text-black border-green-400"
                            >
                              <Download className="h-4 w-4 mr-2" />
                              Download
                            </Button>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="text-center py-8 text-gray-400">
                        <FileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
                        <p>No trading plans available for this date</p>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </main>
        </SidebarInset>
      </SidebarProvider>
    </div>
  )
}
