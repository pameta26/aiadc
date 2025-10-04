# Scan Monitoring & Logs Page

## 🎯 Overview

The **Monitoring** page provides comprehensive real-time monitoring of AI agent discovery scans, task execution, and system performance. This page gives you complete visibility into the scanning operations and helps troubleshoot any issues.

## 🚀 Features

### **✅ Real-time Scan Progress**
- **Live task status** updates every 5 seconds
- **Progress bars** showing completion percentage
- **Task duration** tracking
- **Scanner-specific** progress indicators

### **✅ Discovery Session History**
- **Complete session logs** with detailed results
- **Scanner breakdown** showing individual scanner performance
- **Session duration** and completion status
- **Results summary** (agents found, models found, etc.)

### **✅ Celery Worker Monitoring**
- **Worker health status** and statistics
- **Pool information** (prefork, concurrency)
- **Memory usage** and resource consumption
- **Active task** distribution

### **✅ Task Execution Logs**
- **Real-time log streaming** with filtering
- **Log level filtering** (info, warning, error)
- **Search functionality** across log messages
- **Task correlation** with log entries

## 📊 Page Layout

### **Tab 1: Active Tasks**
Shows currently running scanning tasks with:
- **Task ID** (shortened for readability)
- **Task Type** (discovery_scan, parallel_scan)
- **Status** with visual indicators
- **Progress** with percentage and progress bar
- **Duration** since task started
- **Actions** (view details, stop task)

### **Tab 2: Discovery Sessions**
Historical view of completed scans:
- **Session ID** (shortened)
- **Start Time** and duration
- **Status** (completed, failed, running)
- **Results** summary (agents/models found)
- **Actions** (view detailed session info)

### **Tab 3: Workers**
Celery worker health and performance:
- **Worker Name** and status
- **Pool Configuration** (prefork, concurrency)
- **Memory Usage** (RSS, current/max workers)
- **Task Statistics** (total tasks, performance)
- **Expandable Details** for each worker

### **Tab 4: Task Logs**
Execution logs with filtering:
- **Timestamp** and log level
- **Message** with search capability
- **Task ID** correlation
- **Details** (JSON formatted)
- **Filtering** by level (all, error, warning, info)

## 🎮 Controls

### **Scan Controls**
- **Start Scan** - Triggers standard discovery scan
- **Parallel Scan** - Runs multiple scanners simultaneously
- **Refresh** - Manual data refresh
- **Auto-refresh Toggle** - Enable/disable 5-second auto-refresh

### **Task Management**
- **View Details** - Expand task information
- **Stop Task** - Cancel running tasks
- **Progress Tracking** - Real-time progress updates

### **Log Management**
- **Filter by Level** - Show specific log types
- **Search** - Find specific log messages
- **Real-time Updates** - Live log streaming

## 📈 Real-time Updates

### **Auto-refresh (Every 5 seconds)**
- **Task status** updates
- **Progress percentages** 
- **Worker statistics**
- **New log entries**
- **Session completion** notifications

### **Manual Refresh**
- **Immediate data** reload
- **Force update** of all metrics
- **Clear cache** and reload

## 🔍 Monitoring Capabilities

### **Task Progress Tracking**
```javascript
// Example task progress data
{
  "task_id": "abc123-def456",
  "state": "PROGRESS",
  "progress": 65,
  "status": "Running port scanner",
  "details": {
    "current_scanner": "port",
    "completed_scanners": 2,
    "total_scanners": 4
  }
}
```

### **Session Results**
```javascript
// Example session results
{
  "session_id": "session_123",
  "status": "completed",
  "results": {
    "agents_found": 12,
    "models_found": 8,
    "new_agents": 3,
    "updated_agents": 9
  },
  "scanner_results": [
    {
      "scanner_type": "http_log",
      "status": "completed",
      "items_found": 5,
      "duration": "2.3s"
    }
  ]
}
```

### **Worker Statistics**
```javascript
// Example worker stats
{
  "worker_name": "celery@hostname",
  "pool": {
    "implementation": "prefork",
    "max": 4,
    "current": 4
  },
  "memory": {
    "rss": "256MB"
  },
  "tasks": {
    "total": 1250
  }
}
```

## 🚨 Error Handling

### **Task Failures**
- **Error messages** displayed in task status
- **Retry information** shown for failed tasks
- **Failure details** in log entries
- **Automatic retry** for transient failures

### **Connection Issues**
- **Offline indicators** when API is unavailable
- **Retry mechanisms** for failed requests
- **Error notifications** with actionable messages

### **Performance Issues**
- **Slow task warnings** for long-running operations
- **Memory usage alerts** for high consumption
- **Worker health** monitoring and alerts

## 📱 Responsive Design

### **Mobile Support**
- **Collapsible tables** for small screens
- **Touch-friendly** controls
- **Optimized layouts** for mobile devices
- **Swipe navigation** between tabs

### **Desktop Features**
- **Multi-column layouts** for better data display
- **Hover effects** for interactive elements
- **Keyboard shortcuts** for power users
- **Expandable details** panels

## 🔧 Configuration

### **Refresh Intervals**
```javascript
// Configurable refresh rates
const REFRESH_INTERVALS = {
  ACTIVE_TASKS: 5000,    // 5 seconds
  WORKERS: 10000,        // 10 seconds  
  SESSIONS: 30000,       // 30 seconds
  LOGS: 2000            // 2 seconds
};
```

### **Display Limits**
```javascript
// Configurable display limits
const DISPLAY_LIMITS = {
  ACTIVE_TASKS: 20,
  SESSIONS: 50,
  LOGS: 100,
  WORKERS: 10
};
```

## 🎨 Visual Indicators

### **Status Colors**
- **🟢 Green** - Success, completed, healthy
- **🟡 Yellow** - Warning, pending, in progress
- **🔴 Red** - Error, failed, unhealthy
- **🔵 Blue** - Info, active, running

### **Progress Indicators**
- **Progress Bars** - Visual completion percentage
- **Circular Progress** - Spinning indicators for active tasks
- **Badge Counts** - Number indicators for tabs
- **Status Icons** - Visual status representation

## 📊 Performance Metrics

### **Key Metrics Displayed**
- **Task Completion Rate** - Success vs failure ratio
- **Average Scan Duration** - Performance benchmarking
- **Worker Utilization** - Resource usage efficiency
- **Log Volume** - System activity levels

### **Historical Trends**
- **Scan Frequency** over time
- **Performance Trends** (duration, success rate)
- **Resource Usage** patterns
- **Error Rates** and patterns

## 🚀 Getting Started

### **Access the Monitoring Page**
1. **Navigate** to the Monitoring tab in the sidebar
2. **View active tasks** in the first tab
3. **Check session history** in the second tab
4. **Monitor workers** in the third tab
5. **Review logs** in the fourth tab

### **Start Monitoring Scans**
1. **Click "Start Scan"** to begin discovery
2. **Watch real-time progress** in Active Tasks
3. **Monitor logs** for detailed execution info
4. **Review results** in Discovery Sessions

### **Troubleshoot Issues**
1. **Check error logs** in Task Logs tab
2. **Review failed sessions** in Discovery Sessions
3. **Monitor worker health** in Workers tab
4. **Use search/filter** to find specific issues

---

**The Monitoring page provides complete visibility into your AI agent discovery operations!** 🎉

**Key Benefits:**
- ✅ **Real-time visibility** into scan progress
- ✅ **Historical tracking** of discovery sessions  
- ✅ **Worker health monitoring** for system reliability
- ✅ **Comprehensive logging** for troubleshooting
- ✅ **Interactive controls** for task management
- ✅ **Responsive design** for all devices
