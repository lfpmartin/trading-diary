import React from 'react';
import { Grid, Card, CardContent, Typography, Box } from '@mui/material';
import { Upload as UploadIcon, List as ListIcon, BarChart as ChartIcon, Settings as SettingsIcon } from '@mui/icons-material';

const Dashboard: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Trading Diary Dashboard
      </Typography>
      
      <Grid container spacing={3}>
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Imports
                  </Typography>
                  <Typography variant="h5">0</Typography>
                </Box>
                <UploadIcon color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Trades
                  </Typography>
                  <Typography variant="h5">0</Typography>
                </Box>
                <ListIcon color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Operations
                  </Typography>
                  <Typography variant="h5">0</Typography>
                </Box>
                <ChartIcon color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    P&L Today
                  </Typography>
                  <Typography variant="h5" color="success.main">R$ 0,00</Typography>
                </Box>
                <SettingsIcon color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
      
      <Box mt={4}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Welcome to Trading Diary
            </Typography>
            <Typography color="textSecondary">
              Start by uploading your PDF trade notes to begin tracking your trades. 
              The system will automatically parse your PDFs and extract all the trade information.
            </Typography>
          </CardContent>
        </Card>
      </Box>
    </Box>
  );
};

export default Dashboard;