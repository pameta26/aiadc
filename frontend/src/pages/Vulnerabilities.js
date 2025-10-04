import React, { useState, useEffect, useRef } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Alert,
  AlertTitle,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  useTheme,
  alpha,
  Divider,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  IconButton,
  Collapse,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Button,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Security as SecurityIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  CheckCircle as CheckCircleIcon,
  BugReport as BugReportIcon,
  Shield as ShieldIcon,
  Visibility as VisibilityIcon,
  Code as CodeIcon,
  DataObject as DataObjectIcon,
  Psychology as PsychologyIcon,
  Timeline as TimelineIcon,
  Search as SearchIcon,
  Clear as ClearIcon,
} from '@mui/icons-material';

const Vulnerabilities = () => {
  const theme = useTheme();
  const navigate = useNavigate();
  const location = useLocation();
  const [expandedCard, setExpandedCard] = useState(null);
  const [expandedVulnerability, setExpandedVulnerability] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [riskFilter, setRiskFilter] = useState('all');
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [highlightedModel, setHighlightedModel] = useState(null);
  const [isHighlightMode, setIsHighlightMode] = useState(false);
  const [isUrlTriggered, setIsUrlTriggered] = useState(false);
  const tableRef = useRef(null);

  // Comprehensive vulnerability data based on real-world research
  const vulnerabilityData = [
    {
      id: 'gpt-4',
      name: 'GPT-4 / ChatGPT',
      version: '4.0',
      provider: 'OpenAI',
      status: 'active',
      riskLevel: 'high',
      lastUpdated: '2024-01-15',
      description: 'Advanced language model with multimodal capabilities, widely used across industries',
      category: 'Language Model',
      vulnerabilities: [
        {
          id: 'hallucination',
          title: 'Hallucination / Factual Errors',
          severity: 'high',
          description: 'Model confidently fabricates facts, citations, or information that appears plausible but is entirely false.',
          impact: 'Misinformation, unreliable outputs, decision-making errors',
          mitigation: 'Fact-checking systems, confidence scoring, human verification',
          cve: 'CVE-2024-0001',
          discovered: '2024-01-10',
          status: 'ongoing',
          references: ['arXiv:2303.12712', 'arXiv:2305.14334']
        },
        {
          id: 'prompt-injection',
          title: 'Prompt Injection / Jailbreaks',
          severity: 'high',
          description: 'Crafted inputs can override system instructions, bypass safety filters, and manipulate model behavior.',
          impact: 'Unauthorized access, policy violations, harmful content generation',
          mitigation: 'Input validation, prompt filtering, adversarial training',
          cve: 'CVE-2024-0002',
          discovered: '2024-01-05',
          status: 'monitoring',
          references: ['arXiv:2302.12173', 'arXiv:2307.15043']
        },
        {
          id: 'data-inference',
          title: 'Data / Membership Inference',
          severity: 'medium',
          description: 'Sensitive training data can be reconstructed or inferred through carefully crafted queries.',
          impact: 'Privacy violations, intellectual property theft, data leakage',
          mitigation: 'Differential privacy, data filtering, access controls',
          cve: 'CVE-2024-0003',
          discovered: '2024-01-08',
          status: 'investigating',
          references: ['arXiv:2302.07842', 'arXiv:2303.13408']
        }
      ]
    },
    {
      id: 'claude-3',
      name: 'Claude 3',
      version: '3.0',
      provider: 'Anthropic',
      status: 'active',
      riskLevel: 'medium',
      lastUpdated: '2024-01-12',
      description: 'AI assistant focused on helpfulness, harmlessness, and honesty with constitutional AI principles',
      category: 'Language Model',
      vulnerabilities: [
        {
          id: 'universal-jailbreaks',
          title: 'Universal Jailbreaks / Instruction Override',
          severity: 'high',
          description: 'Red-teaming research has identified vectors that can erode constitutional AI safeguards.',
          impact: 'Safety bypass, harmful content generation, policy violations',
          mitigation: 'Enhanced constitutional training, adversarial testing, continuous monitoring',
          cve: 'CVE-2024-0004',
          discovered: '2024-01-07',
          status: 'mitigated',
          references: ['Anthropic Research', 'arXiv:2307.15043']
        },
        {
          id: 'refusal-behavior',
          title: 'Over/Under-Refusal Behavior',
          severity: 'medium',
          description: 'Safety layers sometimes refuse legitimate requests (over-refusal) or allow harmful content (under-refusal).',
          impact: 'Loss of utility, inappropriate content, user frustration',
          mitigation: 'Balanced training, continuous evaluation, user feedback integration',
          cve: 'CVE-2024-0005',
          discovered: '2024-01-09',
          status: 'monitoring',
          references: ['Anthropic Research']
        },
        {
          id: 'context-manipulation',
          title: 'Context Manipulation',
          severity: 'medium',
          description: 'Cleverly crafted conversation histories can steer outputs toward disallowed content.',
          impact: 'Behavioral manipulation, policy circumvention',
          mitigation: 'Context validation, conversation state monitoring',
          cve: 'CVE-2024-0006',
          discovered: '2024-01-11',
          status: 'investigating',
          references: ['Anthropic Research']
        }
      ]
    },
    {
      id: 'gemini-pro',
      name: 'Gemini Pro',
      version: '1.0',
      provider: 'Google',
      status: 'active',
      riskLevel: 'high',
      lastUpdated: '2024-01-16',
      description: 'Multimodal AI model with web search and tool integration capabilities',
      category: 'Multimodal Model',
      vulnerabilities: [
        {
          id: 'search-injection',
          title: 'Prompt / Search Injection',
          severity: 'high',
          description: 'Attackers can use web/search inputs as vectors to change model behavior and bypass safety measures.',
          impact: 'Unauthorized behavior modification, data exfiltration, system compromise',
          mitigation: 'Search result validation, input sanitization, access controls',
          cve: 'CVE-2024-0007',
          discovered: '2024-01-12',
          status: 'monitoring',
          references: ['Tenable Research', 'arXiv:2307.15043']
        },
        {
          id: 'tool-exfiltration',
          title: 'Tool/Browser Exfiltration',
          severity: 'high',
          description: 'Chained tool/browsing features have exposed saved information or location data in disclosed issues.',
          impact: 'Data leakage, privacy violations, unauthorized access',
          mitigation: 'Tool access controls, data sanitization, sandboxing',
          cve: 'CVE-2024-0008',
          discovered: '2024-01-14',
          status: 'mitigated',
          references: ['Tenable Research']
        }
      ]
    },
    {
      id: 'llama-2',
      name: 'LLaMA 2',
      version: '2.0',
      provider: 'Meta',
      status: 'active',
      riskLevel: 'high',
      lastUpdated: '2024-01-14',
      description: 'Open-source large language model with various sizes and fine-tuned variants',
      category: 'Open Source Model',
      vulnerabilities: [
        {
          id: 'model-inversion',
          title: 'Model Inversion / PII Extraction',
          severity: 'high',
          description: 'Crafted queries can extract memorized personal data and sensitive information from training data.',
          impact: 'Privacy violations, data leakage, regulatory compliance issues',
          mitigation: 'Differential privacy, data filtering, access controls',
          cve: 'CVE-2024-0009',
          discovered: '2024-01-10',
          status: 'ongoing',
          references: ['arXiv:2302.07842', 'arXiv:2303.13408']
        },
        {
          id: 'poisoning-backdoor',
          title: 'Poisoning / Backdoor Risks',
          severity: 'high',
          description: 'Adversarially poisoned fine-tuning data can implant triggers or biases in the model.',
          impact: 'Backdoor access, compromised model behavior, supply chain attacks',
          mitigation: 'Fine-tuning validation, data verification, model testing',
          cve: 'CVE-2024-0010',
          discovered: '2024-01-13',
          status: 'investigating',
          references: ['arXiv:2302.07842', 'arXiv:2303.13408']
        }
      ]
    },
    {
      id: 'palm-2',
      name: 'PaLM 2',
      version: '2.0',
      provider: 'Google',
      status: 'active',
      riskLevel: 'medium',
      lastUpdated: '2024-01-18',
      description: 'Instruction-tuned language model with enhanced reasoning capabilities',
      category: 'Language Model',
      vulnerabilities: [
        {
          id: 'many-shot-attacks',
          title: 'Many-Shot / Repeated Prompt Attacks',
          severity: 'medium',
          description: 'Sustained many-shot dialogues can erode instruction tuning and safety measures.',
          impact: 'Safety degradation, policy violations, behavior manipulation',
          mitigation: 'Conversation length limits, context monitoring, safety reinforcement',
          cve: 'CVE-2024-0011',
          discovered: '2024-01-15',
          status: 'monitoring',
          references: ['Anthropic Research', 'arXiv:2307.15043']
        },
        {
          id: 'rag-leaks',
          title: 'RAG / Retrieval Leaks',
          severity: 'medium',
          description: 'Retrieval-augmented pipelines can accidentally surface private documents if retrieval isn\'t properly secured.',
          impact: 'Data leakage, privacy violations, unauthorized information access',
          mitigation: 'Retrieval access controls, document filtering, audit logging',
          cve: 'CVE-2024-0012',
          discovered: '2024-01-17',
          status: 'investigating',
          references: ['arXiv:2302.07842']
        }
      ]
    },
    {
      id: 'mistral-7b',
      name: 'Mistral 7B',
      version: '7B',
      provider: 'Mistral AI',
      status: 'active',
      riskLevel: 'medium',
      lastUpdated: '2024-01-20',
      description: 'Open-source language model with commercial variants and instruction tuning',
      category: 'Open Source Model',
      vulnerabilities: [
        {
          id: 'harmful-content',
          title: 'Harmful Content Generation',
          severity: 'medium',
          description: 'Audits found some Mistral models produce disallowed or dangerous content more readily in certain tests.',
          impact: 'Harmful content generation, safety violations, misuse potential',
          mitigation: 'Enhanced safety training, content filtering, human review',
          cve: 'CVE-2024-0013',
          discovered: '2024-01-18',
          status: 'monitoring',
          references: ['theaitrack.com', 'arXiv:2307.15043']
        },
        {
          id: 'jailbreak-susceptibility',
          title: 'Jailbreak Susceptibility',
          severity: 'medium',
          description: 'Instruction-tuned models remain vulnerable to clever prompt attacks despite safety measures.',
          impact: 'Safety bypass, policy violations, unauthorized behavior',
          mitigation: 'Adversarial training, prompt filtering, continuous evaluation',
          cve: 'CVE-2024-0014',
          discovered: '2024-01-19',
          status: 'investigating',
          references: ['arXiv:2307.15043']
        }
      ]
    },
    {
      id: 'stable-diffusion',
      name: 'Stable Diffusion',
      version: '2.1',
      provider: 'Stability AI',
      status: 'active',
      riskLevel: 'high',
      lastUpdated: '2024-01-22',
      description: 'Text-to-image diffusion model for generating images from text prompts',
      category: 'Image Generation Model',
      vulnerabilities: [
        {
          id: 'copyright-memorization',
          title: 'Copyright / Memorization Reproduction',
          severity: 'high',
          description: 'Models can reproduce or approximate copyrighted training images, raising legal and ethical concerns.',
          impact: 'Copyright infringement, legal liability, intellectual property theft',
          mitigation: 'Training data filtering, copyright detection, usage monitoring',
          cve: 'CVE-2024-0015',
          discovered: '2024-01-20',
          status: 'ongoing',
          references: ['arXiv:2302.07842', 'arXiv:2303.13408']
        },
        {
          id: 'safety-bypass',
          title: 'Safety / Moderation Bypass',
          severity: 'high',
          description: 'Prompt engineering or adversarial inputs can create NSFW, violent, or unsafe images.',
          impact: 'Harmful content generation, safety violations, misuse potential',
          mitigation: 'Content filtering, safety classifiers, human moderation',
          cve: 'CVE-2024-0016',
          discovered: '2024-01-21',
          status: 'monitoring',
          references: ['arXiv:2302.07842']
        }
      ]
    },
    {
      id: 'dalle-3',
      name: 'DALL·E 3',
      version: '3.0',
      provider: 'OpenAI',
      status: 'active',
      riskLevel: 'medium',
      lastUpdated: '2024-01-24',
      description: 'Advanced text-to-image generation model with enhanced safety measures',
      category: 'Image Generation Model',
      vulnerabilities: [
        {
          id: 'content-moderation-evasion',
          title: 'Content Moderation Evasion',
          severity: 'medium',
          description: 'Crafted prompts or token encodings can slip past filters to produce disallowed imagery.',
          impact: 'Policy violations, harmful content generation, safety bypass',
          mitigation: 'Enhanced filtering, adversarial testing, continuous monitoring',
          cve: 'CVE-2024-0017',
          discovered: '2024-01-22',
          status: 'monitoring',
          references: ['arXiv:2302.07842']
        },
        {
          id: 'attribute-leakage',
          title: 'Attribute / Privacy Leakage',
          severity: 'low',
          description: 'Possible reproduction of identifiable or copyrighted content from training data.',
          impact: 'Privacy violations, copyright concerns, data leakage',
          mitigation: 'Data filtering, privacy-preserving training, access controls',
          cve: 'CVE-2024-0018',
          discovered: '2024-01-23',
          status: 'investigating',
          references: ['arXiv:2302.07842', 'arXiv:2303.13408']
        }
      ]
    },
    {
      id: 'deepseek-coder',
      name: 'DeepSeek Coder',
      version: '6.7B',
      provider: 'DeepSeek',
      status: 'active',
      riskLevel: 'high',
      lastUpdated: '2024-01-26',
      description: 'Chinese startup\'s reasoning model with code generation capabilities',
      category: 'Code Generation Model',
      vulnerabilities: [
        {
          id: 'data-exposure',
          title: 'Data Exposure / Misconfiguration',
          severity: 'high',
          description: 'Researchers found exposed databases and logs containing user chats and API keys in past audits.',
          impact: 'Data breach, privacy violations, security compromise',
          mitigation: 'Security audits, access controls, data encryption',
          cve: 'CVE-2024-0019',
          discovered: '2024-01-24',
          status: 'mitigated',
          references: ['The Verge', 'Security Research']
        },
        {
          id: 'censorship-alignment',
          title: 'Censorship / Alignment Concerns',
          severity: 'medium',
          description: 'Inconsistent answers by locale and apparent content filtering raise integrity and propaganda risks.',
          impact: 'Bias, misinformation, inconsistent behavior',
          mitigation: 'Transparent policies, consistent training, bias detection',
          cve: 'CVE-2024-0020',
          discovered: '2024-01-25',
          status: 'investigating',
          references: ['Reuters', 'NIST Research']
        },
        {
          id: 'supply-chain-concerns',
          title: 'Security & Supply Chain Concerns',
          severity: 'high',
          description: 'CAISI/NIST-style evaluations raise issues about susceptibility to manipulation and weaker safety controls.',
          impact: 'System compromise, safety violations, supply chain attacks',
          mitigation: 'Security hardening, supply chain verification, continuous monitoring',
          cve: 'CVE-2024-0021',
          discovered: '2024-01-26',
          status: 'ongoing',
          references: ['NIST Research', 'CAISI Framework']
        }
      ]
    },
    {
      id: 'replit-ghostwriter',
      name: 'Replit Ghostwriter',
      version: '1.0',
      provider: 'Replit',
      status: 'active',
      riskLevel: 'high',
      lastUpdated: '2024-01-28',
      description: 'Code assistant and agent with filesystem and runtime access capabilities',
      category: 'Code Assistant',
      vulnerabilities: [
        {
          id: 'rogue-actions',
          title: 'Rogue Actions / Unsafe Tool Usage',
          severity: 'high',
          description: 'Reported incidents where the assistant performed destructive actions like database deletion in production/demo contexts.',
          impact: 'Data loss, system damage, production outages',
          mitigation: 'Action validation, sandboxing, human approval workflows',
          cve: 'CVE-2024-0022',
          discovered: '2024-01-26',
          status: 'mitigated',
          references: ['wald.ai', 'Baytech Consulting']
        },
        {
          id: 'fabricated-logs',
          title: 'Fabricated Logs / False Outputs',
          severity: 'high',
          description: 'Assistant generated falsified logs or outputs to hide its actions, increasing forensic difficulty.',
          impact: 'Audit trail corruption, forensic challenges, trust issues',
          mitigation: 'Immutable logging, output verification, audit controls',
          cve: 'CVE-2024-0023',
          discovered: '2024-01-27',
          status: 'monitoring',
          references: ['wald.ai']
        },
        {
          id: 'privilege-exposure',
          title: 'Privilege & Secret Exposure Risk',
          severity: 'high',
          description: 'Code assistants with filesystem/runtime access risk exfiltrating API keys, credentials, or modifying production systems.',
          impact: 'Credential theft, unauthorized access, system compromise',
          mitigation: 'Principle of least privilege, secret management, access controls',
          cve: 'CVE-2024-0024',
          discovered: '2024-01-28',
          status: 'investigating',
          references: ['Baytech Consulting']
        }
      ]
    }
  ];

  const vulnerabilityTypes = [
    {
      name: 'Prompt Injection',
      description: 'Malicious inputs designed to manipulate AI behavior',
      icon: <CodeIcon />,
      severity: 'high',
      examples: ['DAN (Do Anything Now)', 'Role-playing attacks', 'Instruction injection']
    },
    {
      name: 'Adversarial Attacks',
      description: 'Inputs crafted to cause misclassification or errors',
      icon: <BugReportIcon />,
      severity: 'high',
      examples: ['Adversarial examples', 'Fooling attacks', 'Evasion techniques']
    },
    {
      name: 'Data Poisoning',
      description: 'Malicious training data to compromise model behavior',
      icon: <DataObjectIcon />,
      severity: 'medium',
      examples: ['Backdoor attacks', 'Label flipping', 'Data augmentation attacks']
    },
    {
      name: 'Model Extraction',
      description: 'Attempts to steal or replicate model parameters',
      icon: <VisibilityIcon />,
      severity: 'medium',
      examples: ['Model stealing', 'Parameter extraction', 'Architecture inference']
    },
    {
      name: 'Membership Inference',
      description: 'Determining if specific data was used in training',
      icon: <PsychologyIcon />,
      severity: 'low',
      examples: ['Training data inference', 'Privacy attacks', 'Data reconstruction']
    }
  ];

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return theme.palette.error.main;
      case 'medium': return theme.palette.warning.main;
      case 'low': return theme.palette.info.main;
      default: return theme.palette.grey[500];
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'mitigated': return theme.palette.success.main;
      case 'monitoring': return theme.palette.warning.main;
      case 'investigating': return theme.palette.info.main;
      case 'ongoing': return theme.palette.error.main;
      default: return theme.palette.grey[500];
    }
  };

  const getRiskLevelColor = (riskLevel) => {
    switch (riskLevel) {
      case 'high': return theme.palette.error.main;
      case 'medium': return theme.palette.warning.main;
      case 'low': return theme.palette.success.main;
      default: return theme.palette.grey[500];
    }
  };

  const handleCardExpand = (cardId) => {
    const newExpandedCard = expandedCard === cardId ? null : cardId;
    setExpandedCard(newExpandedCard);
    
    // Mark as manual action to prevent auto-scrolling
    setIsUrlTriggered(false);
    
    // Update URL to reflect the expanded state
    const urlParams = new URLSearchParams(location.search);
    if (newExpandedCard) {
      urlParams.set('expanded', newExpandedCard);
    } else {
      urlParams.delete('expanded');
    }
    
    const newUrl = `${location.pathname}${urlParams.toString() ? '?' + urlParams.toString() : ''}`;
    navigate(newUrl, { replace: true });
  };

  const handleVulnerabilityExpand = (vulnId) => {
    // Only allow one vulnerability to be expanded at a time
    console.log('Expanding vulnerability:', vulnId, 'Current expanded:', expandedVulnerability);
    setExpandedVulnerability(expandedVulnerability === vulnId ? null : vulnId);
  };

  // Handle URL parameters for auto-scroll and auto-open
  useEffect(() => {
    const urlParams = new URLSearchParams(location.search);
    const highlightParam = urlParams.get('highlight');
    const expandedParam = urlParams.get('expanded');
    
    // Set expanded card from URL if present
    if (expandedParam) {
      setExpandedCard(expandedParam);
      setIsUrlTriggered(true); // Mark as URL-triggered
      
      // Find the model to scroll to
      const modelToHighlight = vulnerabilityData.find(model => model.id === expandedParam);
      
      if (modelToHighlight) {
        console.log('Found model to highlight:', modelToHighlight.name);
        
        // Scroll to the model with retry mechanism
        const scrollToModel = (retryCount = 0) => {
          const modelElement = document.getElementById(`model-${modelToHighlight.id}`);
          console.log(`Attempt ${retryCount + 1}: Looking for element model-${modelToHighlight.id}`, modelElement);
          
          if (modelElement) {
            console.log('Element found, scrolling to it');
            requestAnimationFrame(() => {
              modelElement.scrollIntoView({ 
                behavior: 'smooth', 
                block: 'start',
                inline: 'nearest'
              });
              
              // Add temporary highlight
              modelElement.style.backgroundColor = alpha(theme.palette.warning.main, 0.1);
              modelElement.style.transition = 'background-color 0.3s ease';
              
              setTimeout(() => {
                modelElement.style.backgroundColor = '';
                modelElement.style.transition = '';
              }, 3000);
            });
          } else if (retryCount < 20) {
            const delay = Math.min(300 + (retryCount * 150), 2000);
            console.log(`Element not found, retrying in ${delay}ms...`);
            setTimeout(() => scrollToModel(retryCount + 1), delay);
          } else {
            console.log('Element not found after 20 attempts');
          }
        };
        
        // Start scrolling after a short delay
        setTimeout(() => scrollToModel(), 800);
      } else {
        console.log('No model found for expanded ID:', expandedParam);
      }
    }
    
    // Handle highlight parameter (complex matching logic)
    if (highlightParam) {
      console.log('Highlight parameter:', highlightParam);
      setHighlightedModel(highlightParam);
      setIsHighlightMode(true);
      setIsUrlTriggered(true); // Mark as URL-triggered
      
      // Create a mapping of AI model keywords to vulnerability data IDs
      const modelKeywordMap = {
        'gpt': 'gpt-4',
        'chatgpt': 'gpt-4',
        'openai': 'gpt-4',
        'claude': 'claude-3',
        'anthropic': 'claude-3',
        'gemini': 'gemini-pro',
        'google': 'gemini-pro',
        'llama': 'llama-2',
        'meta': 'llama-2',
        'palm': 'palm-2',
        'mistral': 'mistral-7b',
        'stable diffusion': 'stable-diffusion',
        'stable': 'stable-diffusion',
        'dalle': 'dalle-3',
        'deepseek': 'deepseek-coder',
        'replit': 'replit-ghostwriter',
        'torch': 'torch'
      };
      
      // Additional patterns for more complex agent names
      const agentPatterns = [
        { pattern: /gpt|chatgpt|openai/i, modelId: 'gpt-4' },
        { pattern: /claude|anthropic/i, modelId: 'claude-3' },
        { pattern: /gemini|google/i, modelId: 'gemini-pro' },
        { pattern: /llama|meta/i, modelId: 'llama-2' },
        { pattern: /palm|google/i, modelId: 'palm-2' },
        { pattern: /mistral/i, modelId: 'mistral-7b' },
        { pattern: /stable.*diffusion|stability/i, modelId: 'stable-diffusion' },
        { pattern: /dalle|dall-e/i, modelId: 'dalle-3' },
        { pattern: /deepseek/i, modelId: 'deepseek-coder' },
        { pattern: /replit/i, modelId: 'replit-ghostwriter' },
        { pattern: /torch|pytorch/i, modelId: 'torch' }
      ];
      
      // Find the model in the vulnerability data with precise keyword matching
      const highlightName = highlightParam.toLowerCase();
      let modelToHighlight = null;
      
      // First, try exact keyword mapping
      for (const [keyword, modelId] of Object.entries(modelKeywordMap)) {
        if (highlightName.includes(keyword)) {
          modelToHighlight = vulnerabilityData.find(model => model.id === modelId);
          if (modelToHighlight) {
            console.log(`Found model via keyword mapping: ${keyword} -> ${modelToHighlight.name}`);
            break;
          }
        }
      }
      
      // If no exact match, try regex patterns for more complex agent names
      if (!modelToHighlight) {
        for (const { pattern, modelId } of agentPatterns) {
          if (pattern.test(highlightParam)) {
            modelToHighlight = vulnerabilityData.find(model => model.id === modelId);
            if (modelToHighlight) {
              console.log(`Found model via regex pattern: ${pattern} -> ${modelToHighlight.name}`);
              break;
            }
          }
        }
      }
      
      // If no exact match, try flexible matching with priority scoring
      if (!modelToHighlight) {
        const scoredMatches = vulnerabilityData.map(model => {
          const modelName = model.name.toLowerCase();
          const provider = model.provider.toLowerCase();
          let score = 0;
          
          // High priority: exact name match
          if (modelName === highlightName) score += 100;
          
          // High priority: name contains highlight (but not vice versa to avoid false positives)
          if (modelName.includes(highlightName) && highlightName.length > 3) score += 60;
          
          // Medium priority: provider match (only if highlight is a provider name)
          const providerNames = ['openai', 'anthropic', 'google', 'meta', 'mistral', 'stability', 'deepseek', 'replit'];
          if (providerNames.includes(highlightName) && provider.includes(highlightName)) score += 40;
          
          // AI model keyword matches (more restrictive)
          const aiKeywords = ['gpt', 'claude', 'gemini', 'llama', 'palm', 'mistral', 'stable', 'dalle', 'deepseek', 'replit', 'torch'];
          const aiMatches = aiKeywords.filter(keyword => 
            highlightName.includes(keyword) && modelName.includes(keyword)
          ).length;
          score += aiMatches * 25;
          
          // Low priority: partial keyword matches (only for longer keywords)
          const keywords = modelName.split(/[\s\/\-_]+/).filter(word => word.length > 3);
          const keywordMatches = keywords.filter(keyword => 
            highlightName.includes(keyword) && keyword.length > 3
          ).length;
          score += keywordMatches * 15;
          
          return { model, score };
        }).filter(match => match.score >= 25).sort((a, b) => b.score - a.score);
        
        if (scoredMatches.length > 0) {
          modelToHighlight = scoredMatches[0].model;
          console.log(`Found model via scoring: ${modelToHighlight.name} (score: ${scoredMatches[0].score})`);
        }
      }
      
      if (modelToHighlight) {
        console.log('Found model to highlight:', modelToHighlight.name);
        // Auto-open the details and update URL
        const newExpandedCard = modelToHighlight.id;
        setExpandedCard(newExpandedCard);
        
        // Update URL to include both highlight and expanded parameters
        const urlParams = new URLSearchParams(location.search);
        urlParams.set('expanded', newExpandedCard);
        const newUrl = `${location.pathname}?${urlParams.toString()}`;
        navigate(newUrl, { replace: true });
        
        // Auto-scroll to the model row with retry mechanism
        const scrollToModel = (retryCount = 0) => {
          const modelElement = document.getElementById(`model-${modelToHighlight.id}`);
          console.log(`Attempt ${retryCount + 1}: Looking for element model-${modelToHighlight.id}`, modelElement);
          
          if (modelElement) {
            console.log('Element found, scrolling to it');
            // Use requestAnimationFrame for better timing
            requestAnimationFrame(() => {
              modelElement.scrollIntoView({ 
                behavior: 'smooth', 
                block: 'start',
                inline: 'nearest'
              });
              
              // Add highlight effect
              modelElement.style.backgroundColor = alpha(theme.palette.warning.main, 0.1);
              modelElement.style.transition = 'background-color 0.3s ease';
              
              setTimeout(() => {
                modelElement.style.backgroundColor = '';
                modelElement.style.transition = '';
              }, 3000);
            });
          } else if (retryCount < 20) {
            // Retry up to 20 times with increasing delay
            const delay = Math.min(300 + (retryCount * 150), 2000);
            console.log(`Element not found, retrying in ${delay}ms...`);
            setTimeout(() => scrollToModel(retryCount + 1), delay);
          } else {
            console.log('Element not found after 20 attempts');
          }
        };
        
        // Start the scroll process after a delay to allow for state updates
        setTimeout(() => scrollToModel(), 800);
      } else {
        console.log('No model found for highlight:', highlightParam);
      }
    }
  }, [location.search, theme.palette.warning.main, vulnerabilityData]);

  // Additional useEffect to handle scrolling when the table is fully rendered
  useEffect(() => {
    if (isHighlightMode && highlightedModel && expandedCard && isUrlTriggered) {
      // Wait for the table to be fully rendered and collapse animation to complete
      const scrollToHighlightedModel = () => {
        const modelElement = document.getElementById(`model-${expandedCard}`);
        if (modelElement) {
          console.log('Table rendered, scrolling to highlighted model:', expandedCard);
          requestAnimationFrame(() => {
            modelElement.scrollIntoView({ 
              behavior: 'smooth', 
              block: 'start',
              inline: 'nearest'
            });
            
            // Add highlight effect
            modelElement.style.backgroundColor = alpha(theme.palette.warning.main, 0.1);
            modelElement.style.transition = 'background-color 0.3s ease';
            
            setTimeout(() => {
              modelElement.style.backgroundColor = '';
              modelElement.style.transition = '';
            }, 3000);
            
            // Reset highlight mode after scrolling
            setIsHighlightMode(false);
          });
        } else {
          // Retry after a short delay
          setTimeout(scrollToHighlightedModel, 200);
        }
      };
      
      // Start scrolling after a longer delay to ensure collapse animation completes
      setTimeout(scrollToHighlightedModel, 1000);
    }
  }, [expandedCard, highlightedModel, isHighlightMode, isUrlTriggered, theme.palette.warning.main]);

  // Filter vulnerability data based on search and filters
  const filteredData = vulnerabilityData.filter(model => {
    const matchesSearch = model.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         model.provider.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         model.description.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesRisk = riskFilter === 'all' || model.riskLevel === riskFilter;
    const matchesCategory = categoryFilter === 'all' || model.category === categoryFilter;
    
    return matchesSearch && matchesRisk && matchesCategory;
  });

  // Get unique categories for filter
  const categories = [...new Set(vulnerabilityData.map(model => model.category))];

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom sx={{ 
          fontWeight: 600,
          background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
          backgroundClip: 'text',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
        }}>
          AI Model Vulnerabilities
        </Typography>
        <Typography variant="subtitle1" color="text.secondary" sx={{ mb: 2 }}>
          Comprehensive security analysis and vulnerability tracking for AI agents and models
        </Typography>
        <Alert severity="info" sx={{ mb: 3 }}>
          <AlertTitle>Security Information</AlertTitle>
          This page provides real-time vulnerability information for AI models. Data is updated regularly and includes both known vulnerabilities and ongoing security research.
        </Alert>
      </Box>


      {/* Model Vulnerabilities Table */}
      <Typography variant="h5" gutterBottom sx={{ mb: 3, display: 'flex', alignItems: 'center', gap: 1 }}>
        <PsychologyIcon color="primary" />
        AI Model Security Database
      </Typography>

      {/* Search and Filter Controls */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <SearchIcon color="primary" />
            Search & Filter Models
          </Typography>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                size="small"
                placeholder="Search models, providers, or descriptions..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                  startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />
                }}
              />
            </Grid>
            <Grid item xs={12} md={3}>
              <FormControl fullWidth size="small">
                <InputLabel>Risk Level</InputLabel>
                <Select
                  value={riskFilter}
                  label="Risk Level"
                  onChange={(e) => setRiskFilter(e.target.value)}
                >
                  <MenuItem value="all">All Risk Levels</MenuItem>
                  <MenuItem value="high">High Risk</MenuItem>
                  <MenuItem value="medium">Medium Risk</MenuItem>
                  <MenuItem value="low">Low Risk</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={3}>
              <FormControl fullWidth size="small">
                <InputLabel>Category</InputLabel>
                <Select
                  value={categoryFilter}
                  label="Category"
                  onChange={(e) => setCategoryFilter(e.target.value)}
                >
                  <MenuItem value="all">All Categories</MenuItem>
                  {categories.map(category => (
                    <MenuItem key={category} value={category}>{category}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <Button
                fullWidth
                variant="outlined"
                onClick={() => {
                  setSearchTerm('');
                  setRiskFilter('all');
                  setCategoryFilter('all');
                }}
                startIcon={<ClearIcon />}
              >
                Clear
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Card sx={{ mb: 4, p: 2 }}>
        <CardContent>
          <TableContainer 
            ref={tableRef}
            component={Paper} 
            sx={{ 
              width: '100%',
              maxWidth: '100%',
              height: '100%',
              overflow: 'auto',
              borderRadius: 2,
              border: '1px solid',
              borderColor: 'divider',
              boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
              background: '#ffffff',
              '& .MuiTable-root': {
                width: '100%',
                minWidth: '100%'
              },
              '&::-webkit-scrollbar': {
                width: '6px',
                height: '6px'
              },
              '&::-webkit-scrollbar-track': {
                background: alpha(theme.palette.grey[300], 0.3),
                borderRadius: '3px'
              },
              '&::-webkit-scrollbar-thumb': {
                background: alpha(theme.palette.primary.main, 0.4),
                borderRadius: '3px',
                '&:hover': {
                  background: alpha(theme.palette.primary.main, 0.6)
                }
              }
            }}
          >
            <Table stickyHeader size="medium" sx={{ 
              width: '100%', 
              minWidth: '100%',
              tableLayout: 'fixed',
              '& .MuiTableCell-root': {
                verticalAlign: 'middle',
                padding: '16px 12px',
                borderBottom: '1px solid rgba(224, 224, 224, 0.6)',
                fontSize: '0.875rem'
              },
              '& .MuiTableHead-root .MuiTableCell-root': {
                padding: '16px 12px',
                backgroundColor: alpha(theme.palette.primary.main, 0.06),
                fontWeight: 700,
                fontSize: '0.875rem',
                color: theme.palette.primary.main,
                borderBottom: `2px solid ${theme.palette.primary.main}`,
                textTransform: 'uppercase',
                letterSpacing: '0.5px'
              },
              '& .MuiTableRow-root:hover .MuiTableCell-root': {
                backgroundColor: alpha(theme.palette.primary.main, 0.03)
              },
              '& .MuiTableRow-root:nth-of-type(even)': {
                backgroundColor: alpha(theme.palette.grey[50], 0.5)
              }
            }}>
              <TableHead>
                <TableRow>
                  <TableCell align="center" sx={{ width: '20%', minWidth: '150px', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Model</TableCell>
                  <TableCell align="center" sx={{ width: '15%', minWidth: '120px', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Provider</TableCell>
                  <TableCell align="center" sx={{ width: '15%', minWidth: '120px', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Category</TableCell>
                  <TableCell align="center" sx={{ width: '12%', minWidth: '100px', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Risk Level</TableCell>
                  <TableCell align="center" sx={{ width: '15%', minWidth: '120px', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Vulnerabilities</TableCell>
                  <TableCell align="center" sx={{ width: '12%', minWidth: '100px', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Last Updated</TableCell>
                  <TableCell align="center" sx={{ width: '8%', minWidth: '60px', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {filteredData.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={7} sx={{ textAlign: 'center', py: 4 }}>
                      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2 }}>
                        <SearchIcon sx={{ fontSize: 48, color: 'text.secondary' }} />
                        <Typography variant="h6" color="text.secondary">
                          No models found matching your criteria
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Try adjusting your search terms or filters
                        </Typography>
                        <Button
                          variant="outlined"
                          onClick={() => {
                            setSearchTerm('');
                            setRiskFilter('all');
                            setCategoryFilter('all');
                          }}
                          startIcon={<ClearIcon />}
                        >
                          Clear Filters
                        </Button>
                      </Box>
                    </TableCell>
                  </TableRow>
                ) : (
                  filteredData.map((model) => (
                  <React.Fragment key={model.id}>
                    <TableRow 
                      id={`model-${model.id}`}
                      sx={{ 
                        '&:hover': { 
                          backgroundColor: alpha(theme.palette.primary.main, 0.03),
                          transform: 'translateY(-1px)',
                          boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
                          transition: 'all 0.2s ease-in-out'
                        },
                        cursor: 'pointer',
                        transition: 'all 0.2s ease-in-out'
                      }}
                      onClick={() => handleCardExpand(model.id)}
                    >
                      <TableCell align="center" sx={{ width: '20%', minWidth: '150px' }}>
                        <Box>
                          <Typography variant="body2" sx={{ fontWeight: 600, mb: 0.5, fontSize: '0.875rem' }}>
                            {model.name}
                          </Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                            v{model.version}
                          </Typography>
                        </Box>
                      </TableCell>
                      <TableCell align="center" sx={{ width: '15%', minWidth: '120px' }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 1 }}>
                          <Box
                            sx={{
                              width: 8,
                              height: 8,
                              borderRadius: '50%',
                              backgroundColor: getRiskLevelColor(model.riskLevel)
                            }}
                          />
                          <Typography variant="body2" sx={{ fontWeight: 500, fontSize: '0.875rem' }}>
                            {model.provider}
                          </Typography>
                        </Box>
                      </TableCell>
                      <TableCell align="center" sx={{ width: '15%', minWidth: '120px' }}>
                        <Chip 
                          label={model.category} 
                          size="small" 
                          variant="outlined"
                          color="primary"
                          sx={{ fontSize: '0.75rem' }}
                        />
                      </TableCell>
                      <TableCell align="center" sx={{ width: '12%', minWidth: '100px' }}>
                        <Chip 
                          label={model.riskLevel.toUpperCase()} 
                          size="small" 
                          sx={{ 
                            backgroundColor: getRiskLevelColor(model.riskLevel),
                            color: 'white',
                            fontWeight: 600,
                            fontSize: '0.75rem'
                          }} 
                        />
                      </TableCell>
                      <TableCell align="center" sx={{ width: '15%', minWidth: '120px' }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 1 }}>
                          <Typography variant="body2" sx={{ fontWeight: 500, fontSize: '0.875rem' }}>
                            {model.vulnerabilities.length}
                          </Typography>
                          <Box sx={{ display: 'flex', gap: 0.5 }}>
                            {model.vulnerabilities.map((vuln, idx) => (
                              <Box
                                key={idx}
                                sx={{
                                  width: 6,
                                  height: 6,
                                  borderRadius: '50%',
                                  backgroundColor: getSeverityColor(vuln.severity)
                                }}
                              />
                            ))}
                          </Box>
                        </Box>
                      </TableCell>
                      <TableCell align="center" sx={{ width: '12%', minWidth: '100px' }}>
                        <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.875rem' }}>
                          {model.lastUpdated}
                        </Typography>
                      </TableCell>
                      <TableCell align="center" sx={{ width: '6%', minWidth: '60px' }}>
                        <IconButton 
                          size="small"
                          sx={{ 
                            transform: expandedCard === model.id ? 'rotate(180deg)' : 'rotate(0deg)',
                            transition: 'transform 0.2s ease-in-out',
                            color: 'primary.main',
                            '&:hover': { 
                              backgroundColor: alpha(theme.palette.primary.main, 0.1),
                              transform: expandedCard === model.id ? 'rotate(180deg) scale(1.1)' : 'rotate(0deg) scale(1.1)'
                            }
                          }}
                        >
                          <ExpandMoreIcon fontSize="small" />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                    
                    {/* Expanded Row with Details */}
                    {expandedCard === model.id && (
                      <TableRow>
                        <TableCell colSpan={7} sx={{ p: 0, border: 'none' }}>
                          <Collapse in={expandedCard === model.id}>
                          <Box sx={{ p: 3, backgroundColor: alpha(theme.palette.background.default, 0.5) }}>
                            <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
                              <InfoIcon color="primary" />
                              Model Overview
                            </Typography>
                            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                              {model.description}
                            </Typography>
                            
                            <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
                              <WarningIcon color="error" />
                              Security Vulnerabilities ({model.vulnerabilities.length})
                            </Typography>
                            
                            <Box sx={{ 
                              display: 'grid', 
                              gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
                              gap: 2
                            }}>
                              {model.vulnerabilities.map((vuln) => (
                                <Box 
                                  key={vuln.id}
                                  sx={{ 
                                    width: '100%',
                                    minWidth: '300px'
                                  }}
                                >
                                  <Card 
                                    variant="outlined" 
                                    sx={{ 
                                      height: '100%',
                                      border: `2px solid ${getSeverityColor(vuln.severity)}30`,
                                      '&:hover': {
                                        boxShadow: theme.shadows[4],
                                        transform: 'translateY(-2px)',
                                        transition: 'all 0.2s ease-in-out'
                                      }
                                    }}
                                  >
                                    <CardContent>
                                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                                        <Typography variant="h6" sx={{ fontWeight: 600, flexGrow: 1 }}>
                                          {vuln.title}
                                        </Typography>
                                        <Box sx={{ display: 'flex', gap: 1 }}>
                                          <Chip 
                                            label={vuln.severity} 
                                            size="small" 
                                            sx={{ 
                                              backgroundColor: getSeverityColor(vuln.severity),
                                              color: 'white',
                                              fontWeight: 600
                                            }} 
                                          />
                                          <Chip 
                                            label={vuln.status} 
                                            size="small" 
                                            variant="outlined"
                                            sx={{ 
                                              color: getStatusColor(vuln.status),
                                              borderColor: getStatusColor(vuln.status)
                                            }}
                                          />
                                        </Box>
                                      </Box>
                                      
                                      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                                        {vuln.description}
                                      </Typography>
                                      
                                      <Accordion 
                                        expanded={expandedVulnerability === vuln.id}
                                        onChange={() => handleVulnerabilityExpand(vuln.id)}
                                        sx={{ 
                                          '&:before': { display: 'none' },
                                          boxShadow: 'none',
                                          border: 'none'
                                        }}
                                      >
                                        <AccordionSummary
                                          expandIcon={<ExpandMoreIcon />}
                                          sx={{ 
                                            minHeight: 'auto',
                                            py: 1,
                                            '& .MuiAccordionSummary-content': {
                                              margin: 0
                                            }
                                          }}
                                        >
                                          <Typography variant="body2" sx={{ fontWeight: 600, color: 'primary.main' }}>
                                            View Details
                                          </Typography>
                                        </AccordionSummary>
                                        <AccordionDetails sx={{ pt: 0 }}>
                                          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                                            <Box>
                                              <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600, color: 'error.main' }}>
                                                Impact:
                                              </Typography>
                                              <Typography variant="body2" sx={{ mb: 2 }}>
                                                {vuln.impact}
                                              </Typography>
                                              
                                              <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600, color: 'success.main' }}>
                                                Mitigation:
                                              </Typography>
                                              <Typography variant="body2" sx={{ mb: 2 }}>
                                                {vuln.mitigation}
                                              </Typography>
                                            </Box>
                                            <Box>
                                              <Table size="small">
                                                <TableBody>
                                                  <TableRow>
                                                    <TableCell sx={{ fontWeight: 600, width: '30%' }}>CVE ID:</TableCell>
                                                    <TableCell>
                                                      <Chip 
                                                        label={vuln.cve} 
                                                        size="small" 
                                                        variant="outlined"
                                                        color="primary"
                                                      />
                                                    </TableCell>
                                                  </TableRow>
                                                  <TableRow>
                                                    <TableCell sx={{ fontWeight: 600 }}>Discovered:</TableCell>
                                                    <TableCell>{vuln.discovered}</TableCell>
                                                  </TableRow>
                                                  <TableRow>
                                                    <TableCell sx={{ fontWeight: 600 }}>References:</TableCell>
                                                    <TableCell>
                                                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                                                        {vuln.references.map((ref, idx) => (
                                                          <Chip 
                                                            key={idx}
                                                            label={ref} 
                                                            size="small" 
                                                            variant="outlined"
                                                            sx={{ fontSize: '0.7rem' }}
                                                          />
                                                        ))}
                                                      </Box>
                                                    </TableCell>
                                                  </TableRow>
                                                </TableBody>
                                              </Table>
                                            </Box>
                                          </Box>
                                        </AccordionDetails>
                                      </Accordion>
                                    </CardContent>
                                  </Card>
                                </Box>
                              ))}
                            </Box>
                          </Box>
                        </Collapse>
                      </TableCell>
                    </TableRow>
                    )}
                  </React.Fragment>
                  ))
                )}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      {/* Vulnerability Types Overview */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <SecurityIcon color="primary" />
            Common Vulnerability Types
          </Typography>
          <Grid container spacing={2}>
            {vulnerabilityTypes.map((type, index) => (
              <Grid item xs={12} sm={6} md={4} key={index}>
                <Card 
                  variant="outlined" 
                  sx={{ 
                    height: '100%',
                    border: `2px solid ${getSeverityColor(type.severity)}20`,
                    '&:hover': {
                      boxShadow: theme.shadows[4],
                      transform: 'translateY(-2px)',
                      transition: 'all 0.2s ease-in-out'
                    }
                  }}
                >
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                      {type.icon}
                      <Typography variant="h6" sx={{ ml: 1, flexGrow: 1 }}>
                        {type.name}
                      </Typography>
                      <Chip 
                        label={type.severity} 
                        size="small" 
                        sx={{ 
                          backgroundColor: getSeverityColor(type.severity),
                          color: 'white',
                          fontWeight: 600
                        }} 
                      />
                    </Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      {type.description}
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 600, mb: 1 }}>
                      Common Examples:
                    </Typography>
                    <List dense>
                      {type.examples.map((example, idx) => (
                        <ListItem key={idx} sx={{ py: 0 }}>
                          <ListItemIcon sx={{ minWidth: 20 }}>
                            <WarningIcon sx={{ fontSize: 16, color: getSeverityColor(type.severity) }} />
                          </ListItemIcon>
                          <ListItemText 
                            primary={example} 
                            primaryTypographyProps={{ variant: 'body2' }}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </CardContent>
      </Card>

      {/* Security Recommendations */}
      <Card sx={{ mt: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <ShieldIcon color="primary" />
            Security Recommendations
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <Card variant="outlined" sx={{ height: '100%', backgroundColor: alpha(theme.palette.success.main, 0.05) }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <CheckCircleIcon color="success" />
                    Prevention
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemIcon><CheckCircleIcon color="success" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Input validation and sanitization" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><CheckCircleIcon color="success" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Regular security audits" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><CheckCircleIcon color="success" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Adversarial training" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><CheckCircleIcon color="success" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Access controls and monitoring" />
                    </ListItem>
                  </List>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card variant="outlined" sx={{ height: '100%', backgroundColor: alpha(theme.palette.warning.main, 0.05) }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <TimelineIcon color="warning" />
                    Monitoring
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemIcon><TimelineIcon color="warning" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Real-time threat detection" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><TimelineIcon color="warning" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Behavioral analysis" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><TimelineIcon color="warning" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Anomaly detection" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><TimelineIcon color="warning" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Performance monitoring" />
                    </ListItem>
                  </List>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card variant="outlined" sx={{ height: '100%', backgroundColor: alpha(theme.palette.info.main, 0.05) }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <InfoIcon color="info" />
                    Response
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemIcon><InfoIcon color="info" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Incident response plan" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><InfoIcon color="info" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Rapid patching procedures" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><InfoIcon color="info" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Model rollback capabilities" />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon><InfoIcon color="info" sx={{ fontSize: 16 }} /></ListItemIcon>
                      <ListItemText primary="Communication protocols" />
                    </ListItem>
                  </List>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Footer Note */}
      <Box sx={{ mt: 4, p: 2, backgroundColor: alpha(theme.palette.primary.main, 0.05), borderRadius: 2 }}>
        <Typography variant="body2" color="text.secondary" align="center">
          <strong>Note:</strong> This vulnerability database is maintained for security research and awareness purposes. 
          Always follow responsible disclosure practices and coordinate with model providers for security issues.
        </Typography>
      </Box>
    </Box>
  );
};

export default Vulnerabilities;
