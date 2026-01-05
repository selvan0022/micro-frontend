import React from 'react';
import { Box, Paper, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip } from '@mui/material';

/**
 * Auth Module - Settings & Admin Panel
 * Only accessible by admins (checked by host)
 */
interface AuthProps {
  apiUrl?: string;
  accessToken?: string;
}

export const Auth: React.FC<AuthProps> = ({ apiUrl, accessToken }) => {
  const roles = [
    { name: 'admin', permissions: ['read', 'create', 'update', 'delete', 'export', 'manage_users', 'manage_roles'] },
    { name: 'user', permissions: ['read', 'create', 'export'] },
    { name: 'viewer', permissions: ['read'] },
  ];

  const users = [
    { id: 1, username: 'admin', email: 'admin@example.com', role: 'admin', status: 'active' },
    { id: 2, username: 'user', email: 'user@example.com', role: 'user', status: 'active' },
    { id: 3, username: 'viewer', email: 'viewer@example.com', role: 'viewer', status: 'active' },
  ];

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        Admin Settings
      </Typography>

      {/* Roles Section */}
      <Paper sx={{ p: 3, mb: 4 }}>
        <Typography variant="h6" gutterBottom>
          Roles & Permissions
        </Typography>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                <TableCell>Role</TableCell>
                <TableCell>Permissions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {roles.map((role) => (
                <TableRow key={role.name}>
                  <TableCell sx={{ fontWeight: 'bold' }}>{role.name}</TableCell>
                  <TableCell>
                    {role.permissions.map((perm) => (
                      <Chip key={perm} label={perm} size="small" sx={{ mr: 1, mb: 1 }} />
                    ))}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      {/* Users Section */}
      <Paper sx={{ p: 3 }}>
        <Typography variant="h6" gutterBottom>
          Users
        </Typography>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                <TableCell>Username</TableCell>
                <TableCell>Email</TableCell>
                <TableCell>Role</TableCell>
                <TableCell>Status</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {users.map((user) => (
                <TableRow key={user.id}>
                  <TableCell>{user.username}</TableCell>
                  <TableCell>{user.email}</TableCell>
                  <TableCell>
                    <Chip label={user.role} color="primary" size="small" />
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={user.status}
                      color={user.status === 'active' ? 'success' : 'default'}
                      size="small"
                    />
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>
    </Box>
  );
};

export default Auth;
